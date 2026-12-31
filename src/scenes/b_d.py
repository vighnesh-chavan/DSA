"""B. Intermediate, Group D."""
from collections import Counter
from scene import *

# Arrows that skip nodes need 'random' listed (it is always empty here), or the curves are cut off.
ARCS_D = ('next', 'random')

def kept_arrow(s, seq):
    """True when the node already pointed at its neighbour before this write."""
    old = s._prev._nodes[seq[s.index].id].next
    return old is not None and old.id == seq[s.index + 1].id

# ---------------------------------------------------------------- 203 Remove Linked List Elements
example(203, {'head': [6, 1, 6, 6, 2, 3, 6], 'val': 6}, [1, 2, 3])
row203 = lambda s: chain(s._init.head)
def view(s):
    row = row203(s); kept = s.nodes or []
    saved = chips('Nodes kept, in order', [fmt(n) for n in kept], mark={i: 'good' for i in range(len(kept))} if s.head is None else {})
    if s._phase == 'end':
        return [linked('List', s, rows=[row], fields=ARCS_D, ptr=[('new head', s._ret, 'good')], mark={n: 'done' if n in kept else 'dim' for n in row}), saved]
    cur = s.head
    seen = row[:row.index(cur) + 1] if cur is not None else row
    mark = {n: 'info' if n in kept else 'bad' if n.val == s.val else 'plain' for n in seen} if s._phase != 'start' else {}
    ptr = [('head', cur, 'active')] if cur is not None else []
    if cur is None and s.index is not None:
        mark = {n: 'done' if n in kept else 'dim' for n in row}
        ptr = [('rewiring', kept[s.index], 'active')]
    return [linked('List', s, rows=[row], fields=ARCS_D, ptr=ptr, mark=mark), saved]
def relinked203(s):
    row = row203(s); a, b = s.nodes[s.index], s.nodes[s.index + 1]
    return row[row.index(a) + 1] != b
scene(203, 'brute', view=view, start='while head',
      plan=['Walk the list once', 'Save only the nodes worth keeping', 'Link the saved nodes to each other'],
      intro=lambda s: f'Delete every node holding {s.val}. A simple way: ignore the arrows at first, collect the nodes that survive, then join them up again.',
      steps=[step('nodes.append(head)', plan=1, tone='good', title=lambda s: f'Keep the node {fmt(s.head)}',
                  calc=lambda s: f'{fmt(s.head)} ≠ {s.val}',
                  say=lambda s: f'{fmt(s.head)} is not the value to delete, so this node is saved as survivor number {len(s.nodes)}.'),
             step('if head.val!=val', plan=0, tone='bad', where=lambda s: not s._branch, title=lambda s: f'Skip this {fmt(s.head)}',
                  calc=lambda s: f'{fmt(s.head)} = {s.val}',
                  say=lambda s: 'Even the very first node can be a target. It is simply never saved.' if s.head == row203(s)[0] else
                      'This was the last node, so the walk is over.' if s.head == row203(s)[-1] else
                      'Back-to-back targets are no trouble here: each one is just not saved.' if row203(s)[row203(s).index(s.head) - 1].val == s.val else f'This node holds {s.val}, so nothing is saved.'),
             step('nodes[index].next=nodes[index+1]', plan=2, tone='move', where=relinked203,
                  title=lambda s: f'Join {fmt(s.nodes[s.index])} straight to {fmt(s.nodes[s.index + 1])}',
                  calc=lambda s: f'{fmt(s.nodes[s.index])} → {fmt(s.nodes[s.index + 1])}',
                  say=lambda s: f'The arrow from {fmt(s.nodes[s.index])} used to lead into removed nodes. It now jumps over them to the next survivor.'),
             step('nodes[index].next=nodes[index+1]', plan=2, tone='info', where=lambda s: not relinked203(s),
                  title=lambda s: f'Keep the arrow from {fmt(s.nodes[s.index])}',
                  calc=lambda s: f'{fmt(s.nodes[s.index])} → {fmt(s.nodes[s.index + 1])}',
                  say='These survivors were already neighbours, so this write keeps their arrow in place.'),
             step('nodes[-1].next=None', plan=2, tone='move', where=lambda s: s.nodes[-1] != row203(s)[-1],
                  title=lambda s: f'Cut the arrow after {fmt(s.nodes[-1])}', calc=lambda s: f'{fmt(s.nodes[-1])} → None',
                  say=lambda s: f'The last survivor still pointed at a removed {s.val}. It must end the list.')],
      facts=lambda s: [('val', s._args['val'], 'alt')],
      outro=lambda s: f'The new list starts at {fmt(s._ret)}. It needed an extra list holding every survivor; rewiring during the walk avoids that.')

def view(s):
    row = row203(s); live = chain(s.dummy)
    gone = [n for n in row if n not in live]
    before = chain(s._prev.dummy) if s._prev is not None and s._prev.dummy is not None else live
    mark = {n: 'bad' if n in before else 'dim' for n in gone}
    if s._phase == 'end':
        return [linked('List, with a dummy node in front', s, rows=[row], fields=ARCS_D, ptr=[('new head', s._ret, 'good')], mark={n: 'done' if n in live else 'dim' for n in row})]
    prev = s.previous
    mark.update({n: 'done' for n in live[1:live.index(prev) + 1]})
    return [linked('List, with a dummy node in front', s, rows=[row], fields=ARCS_D,
                   ptr=[('prev', prev, 'good'), ('check', prev.next, 'active')], mark=mark)]
scene(203, 'fast', view=view, start='while previous.next',
      plan=['Put a dummy node before the head', 'Look at the node after prev', 'Target? Point prev past it', 'Otherwise move prev forward'],
      intro=lambda s: f'To delete a node, the node before it must be changed. The head has nothing before it, so add a dummy node in front. Then even a leading {s.val} is an ordinary case.',
      steps=[step('previous.next=previous.next.next', plan=2, tone='bad',
                  title=lambda s: f'Unlink the {s.val} after prev',
                  calc=lambda s: f'{"dummy" if s.previous == s.dummy else fmt(s.previous)} → {fmt(s.previous.next)}',
                  say=lambda s: 'The head itself was a target. The dummy just points past it, with no special rule.' if s.previous == s.dummy and s.previous.next is not None and s.previous.next.val != s.val else
                      f'The new next node is also {s.val}. prev stays where it is, so that node gets checked too.' if s.previous.next is not None and s.previous.next.val == s.val else
                      'The last node was a target. prev now ends the list.' if s.previous.next is None else
                      f'prev jumps over it to {fmt(s.previous.next)}. prev does not move, because that node has not been checked yet.'),
             step('previous=previous.next', plan=3, tone='move', title=lambda s: f'{fmt(s.previous)} is safe: move prev onto it',
                  calc=lambda s: f'{fmt(s.previous)} ≠ {s.val}',
                  say=lambda s: f'Node {fmt(s.previous)} stays in the list for good. ' + ('Next, check what follows it.' if s.previous.next is not None else 'Nothing follows it, so the pass is complete.'))],
      facts=lambda s: [('val', s._args['val'], 'alt')],
      outro='Return whatever follows the dummy. One pass, and no extra list: only the arrows changed.')

# ---------------------------------------------------------------- 1047 Remove All Adjacent Duplicates
example(1047, {'s': 'cabbaca'}, 'a')
def view(s):
    text = s.s if s._phase != 'end' else s._result
    i = s.index if s._phase == 'step' and s.index is not None else None
    mark = {}
    if i is not None and i + 1 < len(text):
        t = 'bad' if text[i] == text[i + 1] else 'active'
        mark = {i: t, i + 1: t}
    return [array('Current string', list(text), ptr=[('index', min(mark), mark[min(mark)])] if mark and s._phase == 'step' else [], mark=mark)]
def round1047(s): return (len(s._init.s or s._args['s']) - len(s.s)) // 2 + 1
def again1047(s):
    """The same two letters, at the same place, were already compared in an earlier round."""
    return s.index + 1 < len(s._args['s']) - (len(s._args['s']) - len(s.s)) and round1047(s) > 1 and s._args['s'][:s.index + 2] == s.s[:s.index + 2]
scene(1047, 'brute', view=view, start='while True',
      gap=lambda s: f'One letter, "{s._result}", is left, so there is no pair to compare and the search ends.',
      plan=['Scan from the left for two equal neighbours', 'Delete that pair', 'Start the scan again from the beginning'],
      intro='Keep deleting side-by-side twins until none are left. The direct way does exactly that: find the first pair, remove it, and scan the new string from the start.',
      steps=[step('if s[index]==s[index+1]', plan=0, tone='info', where=lambda s: not s._branch,
                  title=lambda s: f'"{s.s[s.index]}" and "{s.s[s.index + 1]}" differ',
                  say=lambda s: f'These two were compared in the first round already. Restarting repeats that work.' if again1047(s) else
                      f'Positions {s.index} and {s.index + 1} are not twins, so look one step to the right.'),
             step('s=s[:index]+s[index+2:]', plan=1, tone='bad', before=True,
                  title=lambda s: f'Delete the pair "{s.s[s.index]}{s.s[s.index]}"',
                  calc=lambda s: f'"{s.s}" → "{s.s[:s.index] + s.s[s.index + 2:]}"',
                  say=lambda s: 'The first twins found. Removing them brings their two neighbours together.' if round1047(s) == 1 else
                      'This pair did not exist at first. The last deletion pushed these two letters together.')],
      facts=lambda s: [('s', s.s, 'alt')],
      outro=lambda s: f'No twins remain: "{s._result}". Every deletion rebuilt the string and restarted the scan, which grows badly on long inputs.')

def view(s):
    i = s.index if s._phase == 'step' else None
    done = {j: 'done' for j in range(i if i is not None else len(s.s) if s._phase == 'end' else 0)}
    stk = s.stack or []
    return [array('String, read left to right', list(s.s), ptr=[('read', i, 'active')], mark=done),
            stack('Letters still alive (top is the right end)', stk, side=False, mark={j: 'good' for j in range(len(stk))} if s._phase == 'end' else {})]
scene(1047, 'fast', view=view, start='for index',
      plan=['Read one letter', 'Same as the top? Cancel both', 'Different? Keep it on top'],
      intro='A new letter can only pair with the last letter still alive. A stack keeps the survivors in order, with that last one on top, so one pass is enough.',
      steps=[step('stack.pop()', plan=1, tone='bad', title=lambda s: f'"{s.char}" cancels the "{s.char}" on top',
                  say=lambda s: f'A second cancellation straight after the last one. The stack handles the chain reaction by itself, and "{s.stack[-1]}" is now on top.' if s.stack and s._prev._prev is not None and len(s._prev._prev.stack or []) > len(s._prev.stack or []) else
                      f'Both vanish, which uncovers "{s.stack[-1]}" as the new top. The next letter is compared with it, so chain reactions need no restart.' if s.stack else 'Both vanish and the stack is empty again. Everything read so far has cancelled out.'),
             step('stack.append(char)', plan=2, tone='move', title=lambda s: f'Keep "{s.char}"',
                  say=lambda s: 'The stack is empty, so there is nothing to pair with yet.' if len(s.stack) == 1 else f'The top is "{s.stack[-2]}", not "{s.char}". It waits for a possible twin later.')],
      outro=lambda s: f'The stack, read bottom to top, is "{s._result}". Each letter was pushed and popped at most once.')

# ---------------------------------------------------------------- 933 Number of Recent Calls
example(933, {'times': [100, 1500, 3100, 3200, 6150]}, [1, 2, 3, 3, 2])
def slots933(s):
    n = len(s._args['times']); got = len(s._args['times']) if s._phase == 'end' else s._args['times'].index(s.time) + 1 if s.time is not None else 0
    return got, s._args['times'][:got] + [None] * (n - got)
def answers933(s): return chips('Answers returned so far', s.results or [], mark={len(s.results) - 1: 'good'} if s.results and s._phase == 'step' else {}, empty='none yet')
def view(s):
    got, vals = slots933(s)
    mark = {}
    if s._phase == 'step':
        mark = {i: 'good' if t >= s.time - 3000 else 'bad' for i, t in enumerate(vals[:got])}
    return [array('Ping times (ms), every one of them stored', vals, mark=mark), answers933(s)]
scene(933, 'brute', view=view, start='for time',
      plan=['Store the new ping', 'Test every stored ping against the last 3000 ms', 'Report how many passed'],
      intro='Each ping asks: how many pings, itself included, happened in the last 3000 milliseconds? The direct way keeps them all and checks each one every time.',
      steps=[step('results.append(sum', plan=1, tone='info', title=lambda s: f'Ping at {s.time}: {s.results[-1]} recent',
                  calc=lambda s: f'count times from {fmt(s.time - 3000)} to {s.time}',
                  say=lambda s: (lambda old: ('The only ping is the new one, so there is just one to count.' if len(s.history) == 1 else 'The cut-off is before time 0, so both pings pass the test.' if s.time < 3000 else f'The oldest ping is exactly on the cut-off, so all {len(s.history)} still count.') if not old else
                                 f'All {len(s.history)} stored pings are tested. {"One is" if old == 1 else str(old) + " are"} older than {s.time - 3000}, yet still tested on every later ping.')(len(s.history) - s.results[-1]))],
      outro='Old pings can never count again, because time only moves forward. Testing them forever is wasted work.')

def view(s):
    got, vals = slots933(s)
    q = s.queue or []
    first = got - len(q)
    mark = {i: 'dim' for i in range(first)}
    if s._phase == 'step' and s._prev is not None and s._prev.queue is not None and first > 0 and s.queue[0] >= s.time - 3000 and len(s.results or []) < got:
        mark[first - 1] = 'bad'
    elif s._phase == 'step' and len(s.results or []) < got and first > 0:
        mark[first - 1] = 'bad'
    return [array('Ping times (ms) as they arrive', vals, mark=mark, window=(first, got - 1) if got else None),
            queue('Queue: pings that can still count', q, mark={0: 'active'} if q else {}), answers933(s)]
scene(933, 'fast', view=view, start='for time',
      plan=['Add the new ping at the back', 'Drop expired pings from the front', 'The queue length is the answer'],
      intro='Times only increase, so the oldest ping is the first to expire. A queue keeps them in that order: expired ones leave from the front and never return.',
      steps=[step('queue.popleft()', plan=1, tone='bad',
                  title=lambda s: f'At {s.time}, ping {s._args["times"][slots933(s)[0] - len(s.queue) - 1]} expires',
                  calc=lambda s: f'{s._args["times"][slots933(s)[0] - len(s.queue) - 1]} < {s.time} − 3000 = {s.time - 3000}',
                  say=lambda s: 'The front is older than the cut-off, so it leaves for good.' + (' The next front is expired too.' if s.queue[0] < s.time - 3000 else f' The new front, {s.queue[0]}, is recent enough, so everything behind it is too.')),
             step('results.append(len(queue))', plan=2, tone='good', title=lambda s: f'Ping at {s.time}: answer {len(s.queue)}',
                  calc=lambda s: f'window {fmt(s.time - 3000)} to {s.time}',
                  say=lambda s: 'The first ping is alone in the queue.' if len(s.results) == 1 else
                      f'{s.queue[0]} sits exactly on the cut-off. The window includes its edge, so it still counts.' if s.queue[0] == s.time - 3000 else
                      'Nothing expired: the new ping simply joins the others.' if len(s.queue) == len(s._prev.queue) + 1 and s.results[-2] == len(s.queue) - 1 else
                      'Only the pings left in the queue are recent. No counting loop is needed.')],
      outro='Each ping entered the queue once and left at most once, so the total work stays proportional to the number of pings.')

# ---------------------------------------------------------------- 1539 Kth Missing Positive Number
def gone1539(s): return [c for c in range(1, (s.candidate or 0) + 1) if c not in s.arr]
def view(s):
    cand, i = s.candidate, s.index
    listed = s._phase == 'step' and i is not None and i > 0 and s.arr[i - 1] == cand
    mark = {j: 'done' for j in range(i or 0)}
    if listed: mark[i - 1] = 'active'
    miss = gone1539(s) if s._phase != 'start' else []
    last = {len(miss) - 1: 'good' if len(miss) == s.k else 'active'} if miss and not listed else {}
    return [array('Listed numbers (sorted)', s.arr, ptr=[('next', i if i is not None and i < len(s.arr) else None, 'info')], mark=mark),
            chips('Missing numbers found so far', miss, mark=last, empty='none yet')]
scene(1539, 'brute', view=view, start='while missing<k',
      plan=['Count upward: 1, 2, 3, …', 'Listed? Move to the next listed number', 'Not listed? One more missing number'],
      intro=lambda s: f'Find the positive number that is number {s.k} among those absent from the list. The direct way: walk 1, 2, 3 and count every absentee.',
      steps=[step('index+=1', plan=1, tone='info', title=lambda s: f'{s.candidate} is listed',
                  say=lambda s: f'{s.candidate} matches listed position {s.index - 1}, so it does not count. ' + (f'Now watch for {s.arr[s.index]}.' if s.index < len(s.arr) else 'No listed numbers remain.')),
             step('missing+=1', plan=2, tone=lambda s: 'good' if s.missing == s.k else 'move', title=lambda s: f'{s.candidate} is missing: count {s.missing}',
                  calc=lambda s: f'{s.missing} of {s.k}',
                  say=lambda s: f'This is missing number {s.k}, so {s.candidate} is the answer.' if s.missing == s.k else
                      f'The next listed number is {s.arr[s.index]}, which is past {s.candidate}.' if s.index < len(s.arr) else f'The list is used up, so {s.candidate} is absent too.')],
      facts=lambda s: [('k', s._args['k'], 'alt')],
      outro=lambda s: f'The answer is {s._result}. The walk visits every number up to the answer, one at a time, even though the list is sorted.')

def probes1539(s):
    lo, hi, seen = 0, len(s.arr), {}
    while s.mid is not None and lo < hi:
        m = (lo + hi) // 2; seen[m] = s.arr[m] - m - 1
        if m == s.mid: break
        if seen[m] < s.k: lo = m + 1
        else: hi = m
    return seen
def view(s):
    n = len(s.arr); left = 0 if s.left is None else s.left; right = n if s.right is None else s.right
    probes = probes1539(s)
    split = s._phase == 'step' and s._prev is not None and (s._prev.left, s._prev.right) == (s.left, s.right)
    mid = s.mid if s._phase == 'step' and not split else None
    mark = {j: 'dim' for j in range(n) if j < left or j >= right}
    if mid is not None: mark[mid] = 'active'
    if split or s._phase == 'end': mark = {j: 'done' if j < left else 'dim' for j in range(n)}
    return [array('Listed numbers; left and right bound the split point', s.arr, ends=True, mark=mark,
                  ptr=[('left', left, 'info'), ('right', right, 'alt'), ('mid', mid, 'active')]),
            array('Numbers missing before each listed value (checked ones)', [probes.get(j) for j in range(n)], ends=True,
                  mark={j: 'bad' if v >= s.k else 'good' for j, v in probes.items()})]
scene(1539, 'fast', view=view, start='while left<right',
      plan=['Probe the middle value', 'Fewer than k missing before it? Go right', 'k or more missing before it? Go left', 'Answer = split position + k'],
      intro=lambda s: f'At position p, a list with no gaps would hold p + 1. So the value minus p minus 1 tells how many numbers are missing before it. Those counts only grow, so search them for where they reach {s.k}.',
      steps=[step('left=mid+1', plan=1, tone='move', title=lambda s: f'Only {s.arr[s.mid] - s.mid - 1} missing before {s.arr[s.mid]}',
                  calc=lambda s: f'{s.arr[s.mid]} − {s.mid} − 1 = {s.arr[s.mid] - s.mid - 1} < {s.k}',
                  say=lambda s: f'Missing number {s.k} lies beyond {s.arr[s.mid]}. That value and everything left of it are settled.'),
             step('right=mid', plan=2, tone='move', title=lambda s: f'{s.arr[s.mid] - s.mid - 1} missing before {s.arr[s.mid]}: enough',
                  calc=lambda s: f'{s.arr[s.mid]} − {s.mid} − 1 = {s.arr[s.mid] - s.mid - 1} ≥ {s.k}',
                  say=lambda s: f'Missing number {s.k} is smaller than {s.arr[s.mid]}, so the answer comes before position {s.mid}.' + (' Exactly k gone still means it is earlier.' if s.arr[s.mid] - s.mid - 1 == s.k else '')),
             step('return left+k', plan=3, tone='good', before=True, title=lambda s: f'{s.left} listed numbers come before the answer',
                  calc=lambda s: f'{s.left} + {s.k} = {s.left + s.k}',
                  say=lambda s: f'Counting up to the answer passes {s.k} missing numbers and {s.left} listed ones, so it is their sum.')],
      facts=lambda s: [('k', s._args['k'], 'alt')],
      outro=lambda s: f'The answer is {s._result}. Three probes replaced a walk through every number from 1.')

# ---------------------------------------------------------------- 703 Kth Largest Element in a Stream
example(703, {'k': 3, 'nums': [4, 6, 8, 2], 'adds': [3, 5, 10, 9, 7]}, [4, 5, 6, 8, 8])
def stream703(s): return s._args['nums'] + s._args['adds']
def answers703(s): return chips('Answers, one per new score', s.results or [], mark={len(s.results) - 1: 'good'} if s.results and s._phase == 'step' else {}, empty='none yet')
def view(s):
    n0 = len(s._args['nums']); seen = len(s.values) if s.values is not None else n0
    vals = stream703(s)[:seen]
    ranked = s.ranked if s.results else []
    return [array('Every score so far, in arrival order', vals, index=False, mark={seen - 1: 'active'} if s._phase == 'step' else {}),
            array('Sorted again, largest first', ranked or [], mark={**{j: 'info' for j in range(s.k - 1)}, s.k - 1: 'good'} if ranked else {}),
            answers703(s)]
scene(703, 'brute', view=view, start='for number in adds',
      plan=['Store the new score', 'Sort all scores again', 'Read the score in rank k'],
      intro=lambda s: f'Scores keep arriving. After each one, report the score ranked {s.k} from the top. The direct way: keep everything and sort it all again.',
      steps=[step('results.append(ranked[k-1])', plan=2, tone='info', title=lambda s: f'Add {s.number}: rank {s.k} is {s.ranked[s.k - 1]}',
                  calc=lambda s: f'{len(s.values)} scores sorted',
                  say=lambda s: f'{s.number} is too small to reach the top {s.k}, but the whole collection was sorted to find that out.' if s.number < s.ranked[s.k - 1] else
                      f'{s.number} enters at rank {s.ranked.index(s.number) + 1} and pushes {s.ranked[s.k]} below rank {s.k}. {s.ranked[s.k]} can never be reported again, yet it stays in every later sort.')],
      facts=lambda s: [('k', s._args['k'], 'alt')],
      outro='Only the top scores ever decide an answer. Keeping and re-sorting the rest is the waste.')

def seeding703(s): return s.number in s._args['nums']
def view(s):
    n0 = len(s._args['nums']); h = s.heap or []
    idx = stream703(s).index(s.number) if s.number is not None else None
    if s._phase == 'end': idx = None
    done = {j: 'done' for j in range(idx if idx is not None else len(stream703(s)) if s._phase == 'end' else 0)}
    over = len(h) > s.k
    return [array(f'Scores: first {n0} are the start, the rest arrive later', stream703(s), ptr=[('new', idx, 'active')], mark=done, index=False),
            heap(f'Min-heap of the {s.k} largest (smallest on top)', h, mark={0: 'bad' if over else 'good'} if h else {}),
            answers703(s)]
def out703(s):
    gone = Counter(list(s._prev.heap) + [s.number]) - Counter(s.heap)
    return next(iter(gone.elements()), None)
scene(703, 'fast', view=view, start='for number in nums',
      plan=['Push the score into the heap', 'More than k inside? Pop the smallest', 'The smallest of the top k is the answer'],
      intro=lambda s: f'Only the {s.k} largest scores matter. Keep just those, and put the smallest of them on top: it is the one in rank {s.k}, and the first to be pushed out.',
      steps=[step('heapq.heappush(heap,number)', plan=0, tone='move', where=seeding703, title=lambda s: f'Start-up: push {s.number}',
                  say=lambda s: f'There is room, so {s.number} is kept for now.' if len(s.heap) <= s.k else f'Now {len(s.heap)} scores are inside, one more than k.'),
             step('heapq.heappop(heap)', plan=1, tone='bad', where=seeding703, title=lambda s: f'Drop the smallest',
                  say=lambda s: f'{(Counter(list(s._prev.heap)) - Counter(s.heap)).most_common(1)[0][0]} has {s.k} scores above it, so it can never be in rank {s.k}. Forget it.'),
             step('results.append(heap[0])', plan=2, tone=lambda s: 'good', title=lambda s: f'Add {s.number}: answer {s.heap[0]}',
                  calc=lambda s: f'{out703(s)} is popped out',
                  say=lambda s: f'{s.number} is below everything kept, so it goes in and comes straight back out. The top stays.' if out703(s) == s.number else
                      f'{s.number} earns a place and pushes out {out703(s)}. The new smallest on top, {s.heap[0]}, is the answer.')],
      facts=lambda s: [('k', s._args['k'], 'alt')],
      outro=lambda s: f'The heap never held more than {s.k + 1} scores, so each new score costs very little however long the stream runs.')

# ---------------------------------------------------------------- 1046 Last Stone Weight
def view(s):
    work = (s.work if s.work is not None else s.stones) or []
    heavy = s.heaviest
    appended = s._phase == 'step' and s._prev is not None and len(work) > len(s._prev.work or [])
    mark = {}
    smashed = s._phase == 'step' and s._prev is not None and len(work) < len(s._prev.work or work)
    if s._phase == 'step' and not smashed: mark = {len(work) - 1: 'active', len(work) - 2: 'active'}
    if smashed and appended is False and heavy != s.second: mark = {len(work) - 1: 'info'}
    if s._phase == 'end': mark = {0: 'good'} if work else {}
    return [array('Stones', work, mark=mark, index=False),
            chips('The two heaviest (red: being smashed)', [heavy, s.second] if smashed else [work[-1], work[-2]] if s._phase == 'step' and len(work) > 1 else [], mark={0: 'bad', 1: 'bad'} if smashed else {0: 'active', 1: 'active'}, empty='none')]
scene(1046, 'brute', view=view, start='while len(work)>1',
      plan=['Sort all the stones', 'Smash the two heaviest', 'Put any leftover piece back', 'Stop when one stone or none remains'],
      intro='Every turn needs the two heaviest stones. The direct way: sort the whole pile each time, then take the last two.',
      steps=[step('work.sort()', plan=0, tone='info', expand=lambda s: ['sort'], title=lambda s: f'Sort {len(s.work)} stones',
                  calc=lambda s: f'heaviest two: {s.work[-1]} and {s.work[-2]}',
                  say=lambda s: 'Now the two heaviest sit at the right end.' if len(s.work) == len(s.stones) else
                      f'Only the {s._prev.work[-1]} at the end was out of place, yet the whole pile of {len(s.work)} is sorted again.' if len(s.work) > 3 and s._prev.work[-1] < s._prev.work[-2] else
                      f'{s.work[-1]} and {s.work[-2]} are next. Finding them cost another sort.' if len(s.work) > 3 else f'Even with only {len(s.work)} stones left, the pile is sorted first.'),
             step('work.append(heaviest-second)', plan=2, tone='move', title=lambda s: f'{s.heaviest} against {s.second} leaves {s.heaviest - s.second}',
                  calc=lambda s: f'{s.heaviest} − {s.second} = {s.heaviest - s.second}',
                  say=lambda s: f'{s.second} is destroyed and {s.heaviest} shrinks to {s.heaviest - s.second}. The leftover is put at the end, out of order.' if len(s.work) == len(s.stones) - 1 else
                      f'The {s.second} disappears. A piece of {s.heaviest - s.second} remains and goes to the end of the pile.'),
             step('if heaviest!=second', plan=1, tone='bad', where=lambda s: not s._branch, title=lambda s: f'{s.heaviest} against {s.second}: both gone',
                  calc=lambda s: f'{s.heaviest} = {s.second}', say='Equal stones destroy each other, so nothing goes back.')],
      facts=lambda s: [('heaviest', '–' if s._sub == 'sort' else s.heaviest, 'info'), ('second', '–' if s._sub == 'sort' else s.second, 'info')],
      outro=lambda s: f'The last stone weighs {s._result}. Sorting everything on every turn is far more than needed: only the top two matter.')

def neg1046(v): return -v
def view(s):
    h = s.heap or []
    pair = [s.heaviest, s.second] if s._phase == 'step' and s.second is not None else []
    return [heap('Max-heap: the heaviest is always on top', h, show=neg1046, mark={0: 'good' if s._phase == 'end' else 'active'} if h else {}),
            chips('The two just taken out', pair, mark={0: 'bad', 1: 'bad'}, empty='none')]
scene(1046, 'fast', view=view, start='while len(heap)>1',
      plan=['Build a heap with the heaviest on top', 'Pop the two heaviest', 'Push back any leftover piece', 'Stop when one stone or none remains'],
      intro='Only the two heaviest stones matter on each turn. A max-heap hands them over one after the other and repairs itself cheaply, without sorting the rest.',
      steps=[step('second=-heapq.heappop(heap)', plan=1, tone='bad', title=lambda s: f'Pop {s.heaviest}, then {s.second}',
                  say=lambda s: 'They are equal, so both stones are destroyed and there is nothing to push back.' if s.heaviest == s.second else
                      'The top comes off, the heap lifts the next heaviest to the top, and that one comes off too.' if len(s.heap) == len(s.stones) - 2 else
                      f'The heap kept {s.heaviest} and {s.second} within reach. The leftovers never forced a full sort.' if len(s.heap) > 1 else
                      f'Only {len(s.heap) + 2} stones were left, so this pair empties most of the heap.'),
             step('heapq.heappush(heap,', plan=2, tone='move', title=lambda s: f'Push back {s.heaviest - s.second}',
                  calc=lambda s: f'{s.heaviest} − {s.second} = {s.heaviest - s.second}',
                  say=lambda s: f'{s.heaviest - s.second} sifts up only as far as it deserves' + (', which here is the very top.' if -s.heap[0] == s.heaviest - s.second else f'; {-s.heap[0]} stays on top.') if s.heap[1:] else 'It is the only stone left in the heap.')],
      outro=lambda s: f'One stone of weight {s._result} remains. Each pop or push costs only the height of the heap.')

# ---------------------------------------------------------------- 946 Validate Stack Sequences
def arrays946(s, i, j):
    return [array('Push order', s.pushed, mark={k: 'done' for k in range(i)}, ptr=[('push_index' if s.push_index is not None else 'next', i if i < len(s.pushed) else None, 'info')], side=True, small=True),
            array('Pop order to reproduce', s.popped, mark={k: 'good' for k in range(j)}, ptr=[('pop_index', j if j < len(s.popped) else None, 'alt')], side=True, small=True)]
def label946(s, c):
    if c.parent is None: return 'start'
    up = s._calls[c.parent]
    if up.name != 'search': return 'start'
    return f'push {s.pushed[up.push_index]}' if c.push_index != up.push_index else f'pop {s.popped[up.pop_index]}'
def view(s):
    c = s._call
    i = c.push_index if c is not None and c.push_index is not None else 0
    j = c.pop_index if c is not None and c.pop_index is not None else 0
    if s._phase == 'end': i, j = len(s.pushed), len(s.popped)
    items = s.stack or []
    tone = 'bad' if s._phase == 'step' and stuck946(s) else 'active'
    return arrays946(s, i, j) + [
        stack('Backtracking stack (top is the right end)', items, side=False,
              mark={len(items) - 1: tone} if items else {})
    ]
def stuck946(s):
    """A call where neither move is possible."""
    return s.push_index == len(s.pushed) and s.pop_index < len(s.popped) and (not s.stack or s.stack[-1] != s.popped[s.pop_index])
scene(946, 'brute', view=view, start='return search',
      plan=['Try pushing the next number first', 'Then try popping, if the top matches', 'Dead end? Undo and try the other move'],
      intro='Each moment allows two moves: push the next number, or pop a matching top. Try both, and back up when stuck.',
      steps=[step('if pop_index==len(popped)', plan=lambda s: 2 if stuck946(s) else 1 if s._branch or label946(s, s._call).startswith('pop') else 0, tone=lambda s: 'good' if s._branch else 'bad' if stuck946(s) else 'move',
                  where=lambda s: s.push_index + s.pop_index > 0,
                  title=lambda s: 'All pops reproduced' if s._branch else f'Stuck: top is {s.stack[-1]}' if stuck946(s) else label946(s, s._call).capitalize(),
                  calc=lambda s: f'Top {s.stack[-1]} ≠ required {s.popped[s.pop_index]}' if stuck946(s) else None,
                  say=lambda s: 'Every required pop has happened in order, so the sequences are valid.' if s._branch else
                      f'Nothing left to push, and {s.popped[s.pop_index]} is buried. Back up.' if stuck946(s) else
                      (f'Pushing is always tried first. The first pop must be {s.popped[0]}, so {s.stack[-1]} just waits.' if s.push_index == 1 else
                       f'No values remain to push. The top {s.stack[-1]} matches the next required pop.' if s.push_index == len(s.pushed) else
                       f'{s.stack[-1]} is the next required pop, but the search still pushes first.' if s.stack[-1] == s.popped[s.pop_index] else
                       f'{s.stack[-1]} goes on top. It now covers {s.stack[-2]}.' if len(s.stack) > 1 else f'The stack holds only {s.stack[-1]} now.') if s._call.push_index != s._calls[s._call.parent].push_index else
                      f'Undo the push of {s.pushed[-1]}, then try the other move: pop {s.popped[s.pop_index - 1]}.' if stuck946(s._prev) else
                      f'{s.popped[s.pop_index - 1]} was on top and is the required pop, so this branch removes it.')],
      outro=lambda s: f'Found after {len([c for c in s._calls if c.name == "search"])} states, one dead end included. Choices can double with each number.')

def view(s):
    i = s.pushed.index(s.number) + 1 if s.number is not None else 0
    j = s.pop_index or 0
    stk = s.stack or []
    return arrays946(s, i, j) + [stack('Stack (top is the right end)', stk, side=False, mark={len(stk) - 1: 'active'} if stk else {})]
scene(946, 'fast', view=view, start='for number',
      plan=['Push the next number', 'While the top is the next pop, pop it', 'Valid if every pop was matched'],
      intro='Pop as soon as the top matches the next required value. Pushing would bury that value beneath a different number, which cannot leave first.',
      steps=[step('stack.append(number)', plan=0, tone='move', title=lambda s: f'Push {s.number}',
                  say=lambda s: f'{s.number} is exactly the next required pop, so it will leave at once.' if s.number == s.popped[s.pop_index] else f'The next required pop is {s.popped[s.pop_index]}, not {s.number}, so {s.number} has to wait.'),
             step('pop_index+=1', plan=1, tone='good', title=lambda s: f'Pop {s.popped[s.pop_index - 1]}: it matches',
                  say=lambda s: 'All required pops are matched.' if s.pop_index == len(s.popped) else
                      f'The new top {s.stack[-1]} is also the next pop, so keep going.' if s.stack and s.stack[-1] == s.popped[s.pop_index] else
                      f'Next required is {s.popped[s.pop_index]}. ' + (f'The top is {s.stack[-1]}, so push more.' if s.stack else 'The stack is empty, so push more.'))],
      outro=lambda s: 'The stack simulation matched the whole pop order. Every number was pushed once and popped once, with no backtracking.')

# ---------------------------------------------------------------- 1472 Design Browser History
example(1472, {'homepage': 'home', 'operations': [['visit', 'news'], ['visit', 'mail'], ['visit', 'maps'], ['back', 2], ['visit', 'shop'], ['forward', 1], ['back', 5], ['forward', 1]]},
        [None, None, None, 'news', None, 'shop', 'home', 'news'])
def calls1472(s):
    res = s.results or []
    return ops('Calls, one at a time', [f'{a} {v}' for a, v in s.operations], current=len(res) if s._sub == 'move' else len(res) - 1 if res and s._phase == 'step' else None, results=res)
def view(s):
    back = s.back or [s.homepage]; fwd = s.forward or []
    return [calls1472(s),
            stack('Back stack: the top is the current page', back, side=False, mark={len(back) - 1: 'info' if s._phase == 'start' else 'good'}),
            stack('Forward stack: the top is the next page', fwd, side=False, mark={len(fwd) - 1: 'info'} if fwd else {})]
def moved1472(s):
    """Pages the finished call moved between the stacks, replayed from the calls made so far."""
    behind, ahead, moved = 1, 0, 0
    for action, value in s.operations[:len(s.results)]:
        if action == 'visit': behind, ahead = behind + 1, 0
        else:
            moved = min(value, behind - 1 if action == 'back' else ahead)
            behind, ahead = (behind - moved, ahead + moved) if action == 'back' else (behind + moved, ahead - moved)
    return moved
scene(1472, 'brute', view=view, start='for operation',
      plan=['Visit: push, and erase the forward stack', 'Back: move pages to the forward stack', 'Forward: move pages back again'],
      intro='Keep two stacks. One holds the path up to the current page, the other holds the pages that were left by going back.',
      steps=[step('results.append(None)', plan=0, tone='move', title=lambda s: f'Visit {s.value}',
                  say=lambda s: f'A new visit makes the forward pages unreachable, so {" and ".join(reversed(s._prev.forward))} must be erased one by one.' if s._prev.forward else f'{s.value} goes on top of the back stack. There is nothing ahead to erase.'),
             step('forward.append(back.pop())', plan=1, tone='move', expand=lambda s: ['move'], title=lambda s: f'Back: move {s.forward[-1]} across',
                  say=lambda s: f'{s.forward[-1]} leaves the back stack and waits on the forward stack. {s.back[-1]} is now the current page.'),
             step('back.append(forward.pop())', plan=2, tone='move', expand=lambda s: ['move'], title=lambda s: f'Forward: bring {s.back[-1]} back',
                  say=lambda s: f'{s.back[-1]} comes off the forward stack and becomes the current page again.'),
             step('results.append(back[-1])', plan=lambda s: 1 if s.action == 'back' else 2, tone='info',
                  title=lambda s: f'{s.action.capitalize()} {s.value}: land on {s.back[-1]}',
                  calc=lambda s: f'{moved1472(s)} page' + ('s' if moved1472(s) != 1 else '') + ' moved across',
                  say=lambda s: f'The forward stack is empty, because the last visit erased it. Nothing moves and {s.back[-1]} stays current.' if moved1472(s) == 0 else ((f'Only {abs(moved1472(s))} steps exist behind, so it stops at {s.back[-1]}. The homepage is never popped.' if s.action == 'back' and abs(moved1472(s)) < s.value else
                      f'Each step back pops one page and pushes it on the forward stack.') if s.action == 'back' else
                      f'The page on top of the forward stack moves back over, one page per step.' if len(s.results) < len(s.operations) else f'The last move brings {s.back[-1]} back from the forward stack.'))],
      outro='Every answer is right, but each step of back or forward moves a page from one stack to the other, and each visit erases a stack.')

def view(s):
    h = s.history or [s.homepage]; cur = s.current or 0; end = s.end or 0
    mark = {i: 'dim' for i in range(end + 1, len(h))}
    mark[cur] = 'info' if s._phase == 'start' else 'good'
    return [calls1472(s), array('One array of pages; faded pages are stale', h, mark=mark, ptr=[('current', cur, 'info' if s._phase == 'start' else 'good'), ('end', end, 'alt')])]
scene(1472, 'fast', view=view, start='for operation',
      plan=['Visit: write after current and reset end', 'Back: subtract, but not below 0', 'Forward: add, but not past end'],
      intro='The history is one line of pages and you stand somewhere on it. So store it in one array, and let back and forward just change a position.',
      steps=[step('results.append(None)', plan=0, tone='move', title=lambda s: f'Visit {s.value}',
                  calc=lambda s: f'current = end = {s.current}',
                  say=lambda s: f'{s.value} is written over the old page at position {s.current}. Setting end here hides everything after it without erasing: {s.history[s.end + 1]} is now stale.' if len(s.history) > s.end + 1 else f'Append {s.value} after the current page. It is the newest page, so end moves with it.'),
             step('results.append(history[current])', plan=lambda s: 1 if s.action == 'back' else 2, tone='info',
                  title=lambda s: f'{s.action.capitalize()} {s.value}: land on {s.history[s.current]}',
                  calc=lambda s: f'max(0, {s._prev.current} − {s.value}) = {s.current}' if s.action == 'back' else f'min({s.end}, {s._prev.current} + {s.value}) = {s.current}',
                  say=lambda s: ((f'Asked for {s.value} steps, but position 0 is the limit. One subtraction, no walking.' if s._prev.current - s.value < 0 else 'Just move the position left. No page is moved or copied.') if s.action == 'back' else
                      f'Position {s._prev.current + s.value} still holds {s.history[s._prev.current + s.value]}, but it lies past end, so it cannot be reached.' if s._prev.current + s.value > s.end and len(s.history) > s._prev.current + s.value else
                      f'Position {s.current} is within end, so the move is allowed.'))],
      outro='Same answers. Back and forward are now a single calculation each, and end marks where the valid history stops.')

# ---------------------------------------------------------------- 1552 Magnetic Force Between Two Balls
def track1552(s, balls, tok='good'):
    pos = sorted(s.position)
    return numline('Track: dots are baskets, arrows are balls', pos[0], pos[-1], mark={p: tok if p in balls else 'info' for p in pos},
                   ptr=[('ball', p, tok) for p in balls])
def view(s):
    chosen = list(s.chosen or []) if s._phase == 'step' else []
    if s._phase == 'end': chosen = [1, 8, 13]
    return [track1552(s, chosen)]
scene(1552, 'brute', view=view, start='for chosen',
      plan=['Pick a set of 3 baskets', 'Find the closest pair of balls in it', 'Keep the largest closest gap seen'],
      intro=lambda s: f'Place {s.m} balls in baskets so that the two closest balls are as far apart as possible. The direct way: try every set of {s.m} baskets.',
      steps=[step('best=max(best,distance)', plan=lambda s: 2 if s.distance == s.best and s.best > s._prev.best else 1 if s._prev.best is not None else 1,
                  tone=lambda s: 'good' if s.best > (s._prev.best or 0) else 'bad',
                  title=lambda s: f'Balls at {s.chosen[0]}, {s.chosen[1]}, {s.chosen[2]}: gap {s.distance}',
                  calc=lambda s: f'min({s.chosen[1]} − {s.chosen[0]}, {s.chosen[2]} − {s.chosen[1]}) = {s.distance}',
                  say=lambda s: f'A new best: every pair is at least {s.distance} apart.' if s.best > (s._prev.best or 0) else
                      f'Moving the third ball to {s.chosen[2]} changes nothing: the balls at {s.chosen[0]} and {s.chosen[1]} are still only {s.chosen[1] - s.chosen[0]} apart.' if s._prev.chosen is not None and s._prev.chosen[:2] == s.chosen[:2] and s.distance == s.chosen[1] - s.chosen[0] == s._prev.distance else
                      f'The pair at {s.chosen[0]} and {s.chosen[1]} is only {s.chosen[1] - s.chosen[0]} apart, which limits this set.' if s.chosen[1] - s.chosen[0] <= s.chosen[2] - s.chosen[1] else
                      f'Here the right-hand pair, {s.chosen[1]} and {s.chosen[2]}, is the tight one at {s.distance}.')],
      facts=lambda s: [('m', s._args['m'], 'alt')],
      outro=lambda s: f'The best possible closest gap is {s._result}. All 20 sets of baskets were measured, and that count explodes as baskets grow.')

def view(s):
    step_ = s._phase == 'step'
    balls = list(s.placed or []) if step_ else []
    if s._phase == 'end': balls = [1, 8, 13]
    pos = sorted(s.position)
    if step_ and s.left == s.mid + 1: ok = True
    else: ok = False
    lo = 1 if s.left is None else s.left; hi = pos[-1] - pos[0] if s.right is None else s.right
    cur = s.mid if step_ else None
    mark = {}
    if cur is not None: mark[cur] = 'good' if s.best == cur else 'bad' if s.right == cur - 1 else 'active'
    if s._phase == 'end': mark[s._result] = 'good'
    track = track1552(s, balls)
    if step_ and s.right >= s.mid and s.left <= s.mid and s._sub != 'guess' and s.basket not in balls:
        track = numline('Track: dots are baskets, arrows are balls', pos[0], pos[-1], mark={p: 'good' if p in balls else 'info' for p in pos},
                        ptr=[('ball', p, 'good') for p in balls] + [('try', s.basket, 'active')])
    return [track, numline('Minimum gap to test (blue is still open)', 1, pos[-1] - pos[0], window=(lo, hi), mark=mark,
                           ptr=([('test', cur, 'active')] if cur is not None else []) + ([('answer', s._result, 'good')] if s._phase == 'end' else []))]
scene(1552, 'fast', view=view, start='while left<=right',
      plan=['Guess a minimum gap', 'Place balls greedily, leftmost first', 'All balls fit? Try a bigger gap', 'Too few fit? Try a smaller gap'],
      intro='Turn it around: for a chosen gap, can all the balls be placed at least that far apart? If a gap works, every smaller gap works too, so binary search the gap.',
      steps=[step('placed=[position[0]]', plan=0, tone='info', expand=lambda s: ['guess'], title=lambda s: f'Guess gap {s.mid}',
                  calc=lambda s: f'middle of {s.left} to {s.right}' if s.left < s.right else f'only {s.left} is left',
                  say=lambda s: (f'The outer baskets are {s.right} apart, so the gap is from 1 to {s.right}. ' if s.right == s.position[-1] - s.position[0] else '') + f'Can {s.m} balls stay at least {s.mid} apart? Put the first ball in the first basket, {s.placed[0]}.'),
             step('placed.append(basket)', plan=1, tone='good', before=True,
                  title=lambda s: f'Test gap {s.mid}: basket {s.basket} is far enough',
                  calc=lambda s: f'{s.basket} − {s.placed[-1]} = {s.basket - s.placed[-1]} ≥ {s.mid}',
                  say=lambda s: 'Take it. Placing each ball as early as possible leaves the most room for the rest.' if len(s.placed) == 1 and s.right == s.position[-1] - s.position[0] else
                      f'It is at least {s.mid} from the ball at {s.placed[-1]}, so ball {len(s.placed) + 1} goes here.'),
             step('if basket-placed[-1]>=mid', plan=1, tone='bad', where=lambda s: not s._branch,
                  title=lambda s: f'Basket {s.basket} is too close',
                  calc=lambda s: f'{s.basket} − {s.placed[-1]} = {s.basket - s.placed[-1]} < {s.mid}',
                  say=lambda s: f'It is nearer than {s.mid} to the last ball at {s.placed[-1]}, so skip it.' if s.basket != s.position[-1] else
                      f'No baskets remain, and only {len(s.placed)} balls fit.' if len(s.placed) < s.m else f'No baskets remain. {len(s.placed)} balls already fit, which is enough.'),
             step('right=mid-1', plan=3, tone='bad', title=lambda s: f'Gap {s.mid} fails: only {len(s.placed)} balls',
                  calc=lambda s: f'keep gaps {s.left} to {s.right}',
                  say=lambda s: f'{s.m} balls are needed. A larger gap would fit even fewer, so {s.mid} and everything above is ruled out.'),
             step('left=mid+1', plan=2, tone='good', title=lambda s: f'Gap {s.mid} works',
                  calc=lambda s: f'balls at {", ".join(map(str, s.placed))}',
                  say=lambda s: f'Record {s.mid} as achievable and look for something wider, between {s.left} and {s.right}.' if s.left < s.right else f'Record {s.mid} as achievable. Only gap {s.left} is still untested.' if s.left == s.right else f'{s.mid} fits and nothing wider is left to test.')],
      facts=lambda s: [('m', s._args['m'], 'alt')],
      outro=lambda s: f'The answer is {s._result}. Four gap tests, each one pass over the baskets, replaced trying every set.')

# ---------------------------------------------------------------- 147 Insertion Sort List
example(147, {'head': [4, 2, 5, 1, 3]}, [1, 2, 3, 4, 5])
def linked147(s):
    n = s.nodes or []
    return bool(n) and s.head is None and n[-1].next is None and all(a.next == b for a, b in zip(n, n[1:]))
def view(s):
    nodes = s.nodes or []
    linking = s._sub == 'link'
    relinked = s._phase == 'end' or linked147(s)
    idx, cur = s.index, s.cursor
    mark = {}
    if s._phase == 'step' and idx is not None and cur is not None and not relinked and not linking:
        swapped = s._branch is None
        mark = {} if swapped else {k: 'done' for k in range(idx + 1)}
        mark[cur - 1 if swapped else cur] = 'active'
    order = nodes if relinked else chain(s._init.head)
    linked_view = linked('Linked list (arrows change only at the end)', s, rows=[order], fields=ARCS_D, mark={n: 'done' for n in order} if relinked else {},
                         ptr=[('head', s._ret, 'good')] if s._phase == 'end' else [('rewired', nodes[idx], 'active')] if linking else
                             [('now', s.head, 'active')] if s._phase == 'step' and s.head is not None and idx is None else [])
    return [linked_view, array('Array of the nodes', [n.val for n in nodes] + [None] * (len(chain(s._init.head)) - len(nodes)), ptr=[('cursor', at, 'active') for at in mark if mark[at] == 'active'] if s.cursor is not None and not linking else [], mark=mark)]
scene(147, 'brute', view=view, start='while head',
      plan=['Copy the nodes into an array', 'Insertion sort the array', 'Relink the list in the new order'],
      intro='A list can only be walked forwards, which makes moving a node back awkward. The simple way out: put the nodes in an array, sort there, then redo the arrows.',
      steps=[step('nodes.append(head)', plan=0, tone='info', title=lambda s: f'Copy node {s.head.val} into the array',
                  say=lambda s: 'All nodes are now in an array, which allows stepping backwards. The linked list does not.' if s.head.next is None else
                      f'Slot {len(s.nodes)} now holds {s.head.val}. The walk goes on along the arrows.'),
             step('nodes[cursor-1],nodes[cursor]=', plan=1, tone='move', expand=lambda s: ['swap'], title=lambda s: f'Swap {s.nodes[s.cursor - 1].val} ahead of {s.nodes[s.cursor].val}',
                  calc=lambda s: f'{s.nodes[s.cursor].val} > {s.nodes[s.cursor - 1].val}',
                  say=lambda s: f'{s.nodes[s.cursor - 1].val} is smaller than its left neighbour, so they trade places and it moves one step left.'),
             step('while cursor>0 and', plan=1, tone='good', where=lambda s: not s._branch,
                  title=lambda s: f'{s.nodes[s.cursor].val} is in place',
                  say=lambda s: f'It reached the front: nothing is smaller so far.' if s.cursor == 0 else f'{s.nodes[s.cursor - 1].val} on its left is not larger, so the first {s.index + 1} are in order.'),
             step('nodes[index].next=', plan=2, tone=lambda s: 'info' if kept_arrow(s, s.nodes) else 'good', expand=lambda s: ['link'],
                  title=lambda s: f'{s.nodes[s.index].val} ' + ('already points to ' if kept_arrow(s, s.nodes) else 'now points to ') + str(s.nodes[s.index + 1].val),
                  say=lambda s: f'That arrow was already right, so writing {s.nodes[s.index].val} → {s.nodes[s.index + 1].val} changes nothing.' if kept_arrow(s, s.nodes) else
                      f'The arrow out of {s.nodes[s.index].val} is redirected to its neighbour in the sorted array.'),
             step('nodes[-1].next=None', plan=2, tone='good', title=lambda s: f'End the list at {s.nodes[-1].val}',
                  calc=lambda s: ' → '.join(str(n.val) for n in s.nodes),
                  say=lambda s: f'{s.nodes[-1].val} is last, so it points at nothing. The arrows now follow the array order.')],
      facts=lambda s: [('cursor', s.cursor - (s._sub == 'swap') if s.cursor is not None else None, 'info')],
      outro='Sorted. It used an extra array with one slot per node, and the arrows were rebuilt afterwards.')

def view(s):
    order = chain(s.dummy) if s._phase != 'end' else chain(s.dummy)
    mark = {}
    if s._phase != 'end':
        for n in order[1:]:
            mark[n] = 'done'
            if n == s.sorted_tail: break
        if s._phase == 'step' and s.current is not None:
            waiting = order.index(s.current) > order.index(s.sorted_tail)
            if waiting: mark[s.current] = 'active'
            else: mark[s.current] = 'good'
    else: mark = {n: 'done' for n in order[1:]}
    ptr = [('head', s._ret, 'good')] if s._phase == 'end' else [('tail', s.sorted_tail, 'info')]
    if s._phase == 'step' and s.current is not None and s.current != s.sorted_tail:
        ptr.append(('current', s.current, 'active' if mark.get(s.current) == 'active' else 'good'))
    searching = s._phase == 'step' and s.previous is not None and s.current is not None and order.index(s.current) > order.index(s.sorted_tail) and s.sorted_tail.val > s.current.val and s._prev.current == s.current
    if searching: ptr.append(('prev', s.previous, 'alt'))
    return [linked('List in its current order (green part is sorted)', s, rows=[order], fields=ARCS_D, ptr=ptr, mark=mark)]
def shown147(s, n): return 'the dummy' if n == s.dummy else str(n.val)
scene(147, 'fast', view=view, start='while sorted_tail.next',
      plan=['Take the first unsorted node', 'Not smaller than the tail? Extend', 'Else search from the dummy for its spot', 'Splice it in there'],
      intro='The nodes themselves can be moved by changing arrows, with no array. Keep a sorted front part, and put each next node where it belongs inside it.',
      steps=[step('current=sorted_tail.next', plan=0, tone='info', title=lambda s: f'Next to place: {s.current.val}',
                  calc=lambda s: f'{s.current.val} vs tail {s.sorted_tail.val}',
                  say=lambda s: f'{s.current.val} is at least the tail, so it is already where it belongs.' if s.current.val >= s.sorted_tail.val else
                      f'{s.current.val} is smaller than the tail {s.sorted_tail.val}, so it belongs further left. Search from the front.'),
             step('sorted_tail=current', plan=1, tone='good', title=lambda s: f'{s.current.val} joins the sorted part', say='No arrow changes: the sorted part simply grows by one.'),
             step('previous=previous.next', plan=2, tone='move', title=lambda s: f'{s.previous.val} stays ahead of {s.current.val}',
                  calc=lambda s: f'{s.previous.val} ≤ {s.current.val}',
                  say=lambda s: f'Move prev onto {s.previous.val}. The node after it is {s.previous.next.val}, ' + ('still not larger.' if s.previous.next.val <= s.current.val else f'the first one larger than {s.current.val}.')),
             step('previous.next=current', plan=3, tone='good', title=lambda s: f'Splice {s.current.val} after {shown147(s, s.previous)}',
                  calc=lambda s: f'{shown147(s, s.previous).replace("the ", "")} → {s.current.val} → {s.current.next.val}',
                  say=lambda s: f'{s.current.val} is smaller than everything in the sorted part, so it goes first, right after the dummy. The dummy makes this an ordinary splice.' if s.previous == s.dummy else
                      f'The tail skips to what followed {s.current.val}, and {s.current.val} is linked in between {s.previous.val} and {s.current.next.val}.')],
      outro='The list is sorted using only arrow changes and a few pointers. A node already in order costs one comparison.')

# ---------------------------------------------------------------- 328 Odd Even Linked List
example(328, {'head': [2, 1, 3, 5, 6, 4, 7]}, [2, 3, 6, 7, 1, 5, 4])
def pos328(s): return {n: f'#{i + 1}' for i, n in enumerate(chain(s._init.head))}
def sorted328(s):
    n = s.nodes or []
    return bool(n) and s.head is None and n[-1].next is None and all(a.next == b for a, b in zip(n, n[1:]))
def view(s):
    row = chain(s._init.head); odd, even = s.odd or [], s.even or []
    done = sorted328(s) or s._phase == 'end'
    mark = {**{n: 'info' for n in odd}, **{n: 'alt' for n in even}}
    order = s.nodes if done else row
    return [linked('List (#1, #2, … are positions)', s, rows=[order], fields=ARCS_D, mark=mark, sub=pos328(s),
                   ptr=[('head', s._ret, 'good')] if s._phase == 'end' else [('rewired', s.nodes[s.index], 'active')] if s._sub == 'link' else
                       [('head', s.head, 'active')] if s.head is not None and s.odd is not None and s._phase == 'step' else []),
            chips('odd: nodes from positions 1, 3, 5 …', [fmt(n) for n in odd], mark={i: 'info' for i in range(len(odd))}),
            chips('even: nodes from positions 2, 4, 6 …', [fmt(n) for n in even], mark={i: 'alt' for i in range(len(even))})]
scene(328, 'brute', view=view, start='while head',
      plan=['Sort the nodes into two groups by position', 'Relink: odd group first, then even group'],
      intro='Nodes in positions 1, 3, 5 go first, then those in positions 2, 4, 6. Position matters, not the value. The simple way: collect the two groups, then relink.',
      steps=[step('(odd if index%2', plan=0, tone='info', title=lambda s: f'Position {s.index}: node {fmt(s.head)}',
                  say=lambda s: 'The first node opens the odd group.' if s.index == 1 else 'The second node opens the even group.' if s.index == 2 else
                      f'Position {s.index} is {"odd" if s.index % 2 else "even"}, so {fmt(s.head)} follows {fmt((s.odd if s.index % 2 else s.even)[-2])} in that group.'),
             step('nodes[index].next=', plan=1, tone=lambda s: 'info' if kept_arrow(s, s.nodes) else 'good', expand=lambda s: ['link'],
                  title=lambda s: f'{fmt(s.nodes[s.index])} ' + ('already points to ' if kept_arrow(s, s.nodes) else 'now points to ') + fmt(s.nodes[s.index + 1]),
                  say=lambda s: f'This is the join: the last odd-position node, {fmt(s.nodes[s.index])}, leads to the first even-position one.' if s.index == len(s.odd) - 1 else
                      f'{fmt(s.nodes[s.index])} must lead to {fmt(s.nodes[s.index + 1])}, the next node of the ' + ('odd' if s.index < len(s.odd) else 'even') + ' group.'),
             step('nodes[-1].next=None', plan=1, tone='good', title=lambda s: f'End the list at {fmt(s.nodes[-1])}', calc=lambda s: ', '.join(fmt(n) for n in s.nodes),
                  say=lambda s: f'{fmt(s.nodes[-1])} points at nothing. Inside each group the original order is kept.')],
      outro='Correct, but the two groups need a list entry for every node. The groups can instead be chained directly while walking.')

def view(s):
    row = chain(s._init.head)
    if s._phase == 'end':
        return [linked('List (#1, #2, … are original positions)', s, rows=[chain(s._ret)], fields=ARCS_D, sub=pos328(s), ptr=[('head', s._ret, 'good')],
                       mark={n: 'info' if i % 2 == 0 else 'alt' for i, n in enumerate(row)})]
    mark = {}
    if s.odd is not None:
        for i, n in enumerate(row):
            if i <= row.index(s.odd): mark[n] = 'info' if i % 2 == 0 else mark.get(n)
            if s.even is None or i <= row.index(s.even): mark[n] = 'alt' if i % 2 else mark.get(n)
    mark = {k: v for k, v in mark.items() if v}
    ptr = [('odd', s.odd, 'info'), ('even', s.even, 'alt')]
    if s.even_head is not None and s.even_head != s.even: ptr.append(('evenHead', s.even_head, 'pink'))
    return [linked('List (#1, #2, … are original positions)', s, rows=[row], fields=ARCS_D, sub=pos328(s), ptr=ptr, mark=mark)]
scene(328, 'fast', view=view, start='while even',
      plan=['Start an odd chain and an even chain', 'Odd tail takes the node after even', 'Even tail takes the node after odd', 'Attach the even chain to the odd tail'],
      intro='The list already alternates odd, even, odd, even. So each chain can simply skip over the other one. Remember where the even chain begins, to attach it at the end.',
      steps=[step('odd=odd.next', plan=1, tone='move', title=lambda s: f'Odd chain: {fmt(chain(s._init.head)[chain(s._init.head).index(s.odd) - 2])} jumps to {fmt(s.odd)}',
                  say=lambda s: f'{fmt(s.odd)} sits right after even, so it is the next odd-position node. The odd tail links past {fmt(s.even)} to reach it.'),
             step('even=even.next', plan=2, tone='move', title=lambda s: f'Even chain reaches {fmt(s.even)}' if s.even is not None else 'Even chain ends here',
                  say=lambda s: f'{fmt(s.even)} sits right after the new odd tail. The even chain skips {fmt(s.odd)} to take it.' if s.even is not None else
                      f'Nothing follows {fmt(s.odd)}, so the last even node now points to None. The loop is over.'),
             step('odd.next=even_head', plan=3, tone='good', title=lambda s: f'Attach {fmt(s.even_head)} after {fmt(s.odd)}',
                  calc=lambda s: f'{fmt(s.odd)} → {fmt(s.even_head)}',
                  say='The odd chain is complete. One arrow from its tail to the saved even start joins the two chains.')],
      outro='Done in one pass with three references. No node was copied; only arrows changed.')

# ---------------------------------------------------------------- 622 Design Circular Queue
example(622, {'k': 3, 'operations': [['enQueue', 10], ['enQueue', 20], ['enQueue', 30], ['enQueue', 40], ['deQueue'], ['enQueue', 40], ['Rear'], ['Front'], ['deQueue'], ['isFull']]},
        [True, True, True, False, True, True, 40, 20, True, False])
def calls622(s):
    res = s.results or []
    return ops('Calls, one at a time', [' '.join(map(str, o)) for o in s.operations], current=len(res) - 1 if res and s._phase == 'step' else None, results=res)
def view(s):
    q = s.queue or []
    return [calls622(s), array('Queue kept as a plain list: position 0 is the front', q + [None] * (s.k - len(q)),
                               ptr=[('front', 0 if q else None, 'good'), ('rear', len(q) - 1 if q else None, 'alt')])]
def did622(s): return s.action + (f' {s.operation[1]}' if len(s.operation) > 1 else '')
scene(622, 'brute', view=view, start='for operation',
      plan=['Full? Refuse to add', 'Add at the back of the list', 'Remove from the front, shifting the rest', 'Read either end'],
      intro=lambda s: f'A queue that holds at most {s.k} items: add at the back, remove at the front. The direct way: an ordinary list, checked against the limit.',
      steps=[step('results.append(', plan=lambda s: (1 if s.success else 0) if s.action == 'enQueue' else 2 if s.action == 'deQueue' else 3,
                  tone=lambda s: 'bad' if s.results[-1] is False and s.action != 'isFull' else 'info',
                  title=lambda s: f'{did622(s)}: {s.results[-1]}',
                  say=lambda s: ((('The list is empty, so it goes to the front.' if len(s.queue) == 1 else f'It joins the back, behind {s.queue[-2]}.') if s.success else f'All {s.k} places are taken, so {s.operation[1]} is refused.') if s.action == 'enQueue' else
                                 f'{s._prev.queue[0]} leaves. The {len(s.queue)} items behind it all shift one place forward.' if s.action == 'deQueue' else
                                 f'The last item of the list is the rear: {s.queue[-1]}.' if s.action == 'Rear' else f'The front is always at position 0: {s.queue[0]}.' if s.action == 'Front' else
                                 f'{len(s.queue)} of {s.k} places are used.'))],
      facts=lambda s: [('k', s._args['k'], 'alt'), ('success', s.success if s.action in ('enQueue', 'deQueue') else '–', 'info')],
      outro='Every answer is correct, but removing the front moves all the other items. With a large queue that is slow.')

def view(s):
    buf = s.buffer or [None] * s.k; size = s.size or 0; front = s.front or 0
    return [calls622(s), array(f'Fixed ring of {s.k} slots (after the last comes slot 0)', buf, mark={(front + i) % s.k: 'info' for i in range(size)},
                               ptr=[('front', front, 'good'), ('rear', (front + size - 1) % s.k if size else None, 'alt')])]
scene(622, 'fast', view=view, start='for operation',
      plan=['Add at front + size, wrapping around', 'Remove by moving front one slot', 'Full or empty is just the size', 'Read either end directly'],
      intro='Keep the items where they are and move the labels instead. A fixed array plus the front slot and the size is enough; positions wrap around to 0 after the end.',
      steps=[step('results.append(', plan=lambda s: (0 if s.success else 2) if s.action == 'enQueue' else 1 if s.action == 'deQueue' else 2 if s.action in ('isFull', 'isEmpty') else 3,
                  tone=lambda s: 'bad' if s.results[-1] is False and s.action != 'isFull' else 'info',
                  title=lambda s: f'{did622(s)}: {s.results[-1]}',
                  calc=lambda s: (f'slot ({s.front} + {s.size - 1}) wraps to {s.rear}' if s.front + s.size - 1 >= s.k else f'slot {s.front} + {s.size - 1} = {s.rear}') if s.action == 'enQueue' and s.success else
                      f'size {s.size} = limit {s.k}' if s.action == 'enQueue' else f'front moves to slot {s.front}' if s.action == 'deQueue' else None,
                  say=lambda s: ((((f'The queue is empty, so it goes into the front slot itself.' if s.size == 1 else f'Skip {s.size - 1} ' + ('slot' if s.size == 2 else 'slots') + f' from the front to reach free slot {s.rear}. No searching.') if s.front + s.size - 1 < s.k else f'Past the last slot, so it wraps to slot {s.rear}, which was freed earlier. No item had to move.') if s.success else 'Size already equals the limit, so nothing is written.') if s.action == 'enQueue' else
                                 'The old front slot is emptied and front steps forward. The other items stay put.' if s.action == 'deQueue' else
                                 f'Rear is computed from front and size: slot {(s.front + s.size - 1) % s.k}, even though it lies left of front.' if s.action == 'Rear' else
                                 f'front points straight at {s.buffer[s.front]}.' if s.action == 'Front' else f'Size is {s.size} and there are {s.k} slots.'))],
      facts=lambda s: [('k', s._args['k'], 'alt')],
      outro='Every operation is a little arithmetic, however large the queue is, and no item is ever moved.')

# ---------------------------------------------------------------- 1209 Remove All Adjacent Duplicates in String II
example(1209, {'s': 'abbcccbad', 'k': 3}, 'aad')
def view(s):
    text = s.s if s._phase != 'end' else s._result
    mark = {}
    if s._phase == 'step' and s.index is not None and s.count is not None and s.index < len(text):
        mark = {j: 'bad' if s.count == s.k else 'active' for j in range(s.index - s.count + 1, s.index + 1)}
    return [array('Current string (highlighted: the run being counted)', list(text), ptr=[('index', s.index, mark[s.index])] if s.index in mark and s._phase == 'step' else [], mark=mark)]
scene(1209, 'brute', view=view, start='while True',
      gap=lambda s: f'The scan of "{s._result}" reached the end without finding a run of {s.k}, so the search stops.',
      plan=['Count equal letters in a row', 'A run of k? Cut it out', 'Start scanning again from the beginning'],
      intro=lambda s: f'Whenever {s.k} equal letters stand side by side, delete them, and repeat. The direct way: scan for such a run, cut it out, and scan again.',
      steps=[step('if count==k', plan=0, tone='info', where=lambda s: not s._branch, title=lambda s: f'Run of "{s.s[s.index]}": {s.count}',
                  calc=lambda s: f'{s.count} of {s.k}',
                  say=lambda s: (f'"{s.s[s.index]}" differs from "{s.s[s.index - 1]}", so counting starts over at 1.' if s.count == 1 else f'Another "{s.s[s.index]}". The run grows, but is still short of {s.k}.') +
                      (' This stretch was counted before the restart.' if len(s.s) < len(s._args['s']) and s.index == 1 and s.s[:2] == s._args['s'][:2] else '')),
             step('s=s[:index-k+1]+s[index+1:]', plan=1, tone='bad', before=True, title=lambda s: f'Three "{s.s[s.index]}" in a row: cut',
                  calc=lambda s: f'"{s.s}" → "{s.s[:s.index - s.k + 1] + s.s[s.index + 1:]}"',
                  say=lambda s: 'The first full run. The letters on either side now meet, which may create a new run.' if len(s.s) == len(s._args['s']) else 'The earlier cut pushed these together into a new run. It was found only by scanning again.')],
      facts=lambda s: [('k', s._args['k'], 'alt'), ('s', s.s, 'alt')],
      outro=lambda s: f'No run of {s.k} is left: "{s._result}". Every cut rebuilt the string and started the scan over.')

def view(s):
    i = s.index if s._phase == 'step' else None
    done = {j: 'done' for j in range(i if i is not None else len(s.s) if s._phase == 'end' else 0)}
    stk = s.stack or []
    return [array('String, read once', list(s.s), ptr=[('read', i, 'active')], mark=done),
            stack('Stack of (letter × run length)', stk, side=False, show=lambda x: f'{x[0]} × {x[1]}', mark={len(stk) - 1: 'active'} if stk and s._phase == 'step' else {})]
def before1209(s): return s._prev.stack or []
scene(1209, 'fast', view=view, start='for index',
      plan=['Read one letter', 'Same as the top? Raise its count', 'Different? Start a new entry', 'Count reaches k? Pop the entry'],
      intro='Do not rescan. Remember, for each surviving run, its letter and length. When a run is deleted, the run beneath is on top again with its count still intact.',
      steps=[step('stack.append([char,1])', plan=2, tone='move', title=lambda s: f'"{s.char}" starts a new run',
                  say=lambda s: 'The stack is empty, so this is the first run.' if len(s.stack) == 1 else f'The top run is "{s.stack[-2][0]}", a different letter, so it stays underneath.'),
             step('stack[-1][1]+=1', plan=1, tone='info', where=lambda s: s.stack[-1][1] < s.k, title=lambda s: f'"{s.char}" grows its run to {s.stack[-1][1]}',
                  say=lambda s: f'{s.k - s.stack[-1][1]} more "{s.char}" would delete it.'),
             step('stack.pop()', plan=3, tone='bad', title=lambda s: f'Third "{s.char}": the run vanishes',
                  calc=lambda s: f'{s.char} × {s.k} removed',
                  say=lambda s: 'The stack is empty again.' if not s.stack else f'A chain reaction: the last deletion left "{s.char}" × {s.k - 1} on top, so this one letter completed it, with no rescan.' if len(s._prev.stack) < len(s._prev._prev.stack or []) else f'Underneath, "{s.stack[-1][0]} × {s.stack[-1][1]}" is waiting with its count intact. Later letters can continue it.')],
      facts=lambda s: [('k', s._args['k'], 'alt'), ('stack', f'{len(s.stack or [])} entr' + ('y' if len(s.stack or []) == 1 else 'ies'), 'alt')],
      outro=lambda s: f'Writing each entry out by its count gives "{s._result}". One pass over the string was enough.')

# ---------------------------------------------------------------- 341 Flatten Nested List Iterator
example(341, {'nestedList': [1, [2, [3, 4], 5], 6]}, [1, 2, 3, 4, 5, 6])
def walk341(item, path=()):
    yield path, item
    if isinstance(item, list):
        for i, x in enumerate(item): yield from walk341(x, path + (i,))
def tree341(s, current=None):
    root = s._args['nestedList']; got = set(s.answer or [])
    nodes = []
    for path, item in walk341(root):
        leaf = not isinstance(item, list)
        leaves = [x for _, x in walk341(item) if not isinstance(x, list)]
        tok = 'active' if current is not None and item == current else 'good' if leaf and item in got else 'done' if not leaf and all(x in got for x in leaves) else 'plain'
        nodes.append((path, path[:-1] if path else None, item if leaf else '[ ]', tok))
    return nary('The nested list as a tree ([ ] is a list)', nodes)
def out341(s): return chips('Integers produced, in order', s.answer or [], empty='none yet')
def view(s):
    cur = s.item if s._phase == 'step' else None
    return [tree341(s, cur), out341(s)]
scene(341, 'brute', view=view, start='visit(nestedList)',
      plan=['Look at items left to right', 'Integer: add it to the output', 'List: go inside it first, then carry on'],
      intro='Lists can be nested to any depth, and the integers must come out left to right. Recursion handles the depth: flatten everything up front.',
      steps=[step('answer.append(item)', plan=1, tone='good', title=lambda s: f'Output {s.item}',
                  say=lambda s: 'The walk has returned to the outer list and takes its last item.' if s.item == s._args['nestedList'][-1] else 'A plain integer at the top level.' if s.item in s._args['nestedList'] else
                      f'It sits inside {fmt(s.items)}, so it comes before anything to the right of that list.' if s.items.index(s.item) == 0 else
                      f'The inner list is finished, so {fmt(s.items)} resumes where it paused.' if isinstance(s.items[s.items.index(s.item) - 1], list) else f'The next item along in {fmt(s.items)}.'),
             step('visit(item)', plan=2, tone='move', before=True, title=lambda s: f'Go inside the list {fmt(s.item)}',
                  say=lambda s: 'The outer walk pauses here. Recursion remembers where to resume.' if s.item in s._args['nestedList'] else 'A list inside a list: one level deeper. Two walks are now paused.')],
      outro='Everything was flattened before the first value could be used. An iterator should ideally only do work when the next value is asked for.')

def view(s):
    stk = s.stack or []
    cur = None
    if s._phase == 'step' and s.item is not None and s._prev is not None:
        cur = s.item if len(stk) >= len(s._prev.stack or []) else None
    return [tree341(s, cur),
            stack('Stack: each open list and the next position in it', stk, side=False, show=lambda f: f'{fmt(f[0])} next {f[1]}', mark={len(stk) - 1: 'active'} if stk else {}),
            out341(s)]
scene(341, 'fast', view=view, start='while stack',
      plan=['Read the next item of the top list', 'Integer: output it. List: push it', 'Top list used up: pop it'],
      intro='Replace recursion with an explicit stack that records, for every open list, where to continue. The walk can then stop after any integer and resume later.',
      steps=[step('answer.append(item)', plan=1, tone='good', title=lambda s: f'Output {s.item}',
                  say=lambda s: f'The top list moves its position on to {s.stack[-1][1]}. An iterator could return {s.item} now and stop here.' if s.item == s.answer[0] else
                      f'The paused list {fmt(s.stack[-1][0])} resumes exactly where its saved position says.' if s.stack[-1][1] > 1 and isinstance(s.stack[-1][0][s.stack[-1][1] - 2], list) else
                      f'First item of the list just opened. Its saved position moves to 1.' if s.stack[-1][1] == 1 else f'Position {s.stack[-1][1] - 1} of the same list. That list is now used up.'),
             step('stack.append((item,0))', plan=1, tone='move', title=lambda s: f'Open the list {fmt(s.item)}',
                  say=lambda s: f'The list below already remembers to resume at position {s.stack[-2][1]}, so nothing is lost by going inside.'),
             step('stack.pop()', plan=2, tone='info', title=lambda s: f'Finished {fmt(s.items)}',
                  say=lambda s: f'No items remain in it. Popping returns to {fmt(s.stack[-1][0])} at position {s.stack[-1][1]}.' if s.stack else 'The outermost list is finished, so there is nothing left to produce.')],
      outro='Same order as recursion, but the state lives in the stack, so work can be done one value at a time. This run collects every value.')

# ---------------------------------------------------------------- 856 Score of Parentheses
def view(s):
    toks = s.tokens if s.tokens is not None else list(s.s)
    mark = {}
    if s._phase == 'step' and s.right is not None:
        mark = {i: 'active' for i in range(s.left, s.right + 1)}
        if s._sub == 'back': mark[s.left] = 'info'
    mark.update({i: 'good' for i, t in enumerate(toks) if not isinstance(t, str) and i not in mark})
    return [array('Brackets; solved parts are replaced by their score', toks, ptr=[('left', s.left, mark[s.left]), ('right', s.right, 'active')] if s._phase == 'step' and s.left in mark and s.right in mark and s.left is not None else [], mark=mark)]
scene(856, 'brute', view=view, start='while',
      plan=['Find the first closing bracket', 'Walk back to its opening bracket', 'Replace the pair by its score', 'Add up what is left'],
      intro='The rules: "()" scores 1, brackets around something double its score, and neighbours add. The direct way: repeatedly solve an innermost pair.',
      steps=[step('left-=1', plan=1, tone='info', expand=lambda s: ['back'], title=lambda s: f'Walk back past {s.tokens[s.left + 1]}',
                  say=lambda s: f'{s.tokens[s.left + 1]} is a score, not "(". The opening bracket is further left.'),
             step('tokens[left:right+1]=[score]', plan=2, tone='move', before=True, title=lambda s: 'An empty pair scores 1' if not s.inside else f'Wrapping {" + ".join(map(str, s.inside))} doubles it',
                  calc=lambda s: '"()" → 1' if not s.inside else f'2 × ({" + ".join(map(str, s.inside))}) = {s.score}',
                  say=lambda s: ('This pair has nothing inside. It is solved first and written back as a number.' if s.tokens.count(1) == 0 else 'Another innermost pair with nothing inside.') if not s.inside else
                      ('The inside is already a number, so the outer pair just doubles it.' if len(s.inside) == 1 else 'Neighbours inside the same pair are added first, then doubled.'))],
      facts=lambda s: [('inside', '–' if s._sub == 'back' else f'{len(s.inside)} entr' + ('y' if len(s.inside) == 1 else 'ies'), 'alt'), ('score', '–' if s._sub == 'back' else s.score, 'info')] if s._phase == 'step' else [],
      outro=lambda s: f'The score is {s._result}. Each reduction scanned the list again to find its pair and then rebuilt it.')

def depth856(text, i): return text[:i + 1].count('(') - text[:i + 1].count(')')
def view(s):
    i = s.index if s._phase == 'step' else None
    n = len(s.s); seen = i + 1 if i is not None else n if s._phase == 'end' else 0
    mark = {}
    for j in range(1, seen):
        if s.s[j - 1: j + 1] == '()': mark[j - 1] = mark[j] = 'good'
    if i is not None and not (i and s.s[i - 1:i + 1] == '()'): mark[i] = 'active'
    return [array('Brackets, read left to right', list(s.s), ptr=[('now', i, 'active')], mark=mark, index=False),
            array('Open brackets remaining after each one (the depth)', [depth856(s.s, j) if j < seen else None for j in range(n)], index=False,
                  mark={i: 'active'} if i is not None else {})]
scene(856, 'fast', view=view, start='for index',
      plan=['An opening bracket goes one level deeper', 'A closing bracket comes back up', 'Closes "()"? Add 1, doubled per open bracket'],
      intro='Every point comes from a "()" pair. Each bracket wrapped around it doubles that 1. So only the number of brackets still open around a "()" is needed: that is its depth.',
      steps=[step('depth+=1', plan=0, tone='info', title=lambda s: f'Open: depth {s.depth}',
                  say=lambda s: 'The outermost bracket. Whatever is inside will be doubled once.' if s.index == 0 else
                      f'Back down to depth {s.depth}: a second group inside the same outer bracket.' if s.s[s.index - 1] == ')' else
                      f'Deeper still. A pair closed here would be worth {2 ** (s.depth - 1)}.' if s.depth > 2 else f'A pair closed at this level would be worth {2 ** (s.depth - 1)}.'),
             step('score+=1<<depth', plan=2, tone='good', title=lambda s: f'"()" at depth {s.depth} adds {2 ** s.depth}',
                  calc=lambda s: ' × '.join(['1'] + ['2'] * s.depth) + f' = {2 ** s.depth}; total {s.score}',
                  say=lambda s: f'This pair is wrapped by {s.depth} outer ' + ('bracket' if s.depth == 1 else 'brackets') + f', so its 1 point is doubled {s.depth} ' + ('time.' if s.depth == 1 else 'times.')),
             step('if s[index-1]=="("', plan=1, tone='move', where=lambda s: not s._branch, title=lambda s: f'Close a wrapper: depth {s.depth}', calc='adds nothing',
                  say=lambda s: 'The whole expression is closed. Every pair has already been counted.' if s.depth == 0 else 'This bracket only wraps other pairs. Its doubling was already applied when they were counted.')],
      outro=lambda s: f'The score is {s._result}, found in one pass with two numbers and no list to rebuild.')

# ---------------------------------------------------------------- 1283 Smallest Divisor Given a Threshold
example(1283, {'nums': [3, 7, 11, 18], 'threshold': 9}, 6)
def up1283(x, d): return -(-x // d)
def parts1283(s, d): return ' + '.join(str(up1283(x, d)) for x in s.nums) + f' = {sum(up1283(x, d) for x in s.nums)}'
def nums1283(s, d):
    return array('Numbers; below each: number ÷ divisor, rounded up', s.nums, index=False, heads=[f'→ {up1283(x, d)}' if d else '' for x in s.nums])
def view(s):
    d = s.divisor if s._phase != 'start' else None
    ok = d is not None and s.total <= s.threshold
    mark = {x: 'bad' for x in range(1, d or 1)}
    if d: mark[d] = 'good' if ok else 'bad'
    return [numline('Divisor being tried', 1, max(s.nums), mark=mark, ptr=[('try', d, 'good' if ok else 'active')]), nums1283(s, d)]
scene(1283, 'brute', view=view, start='for divisor',
      plan=['Try the next divisor', 'Add up the rounded-up quotients', 'First total within the limit wins'],
      intro=lambda s: f'Find the smallest divisor whose rounded-up quotients add to at most {s.threshold}. The direct way: try 1, 2, 3 and so on.',
      steps=[step('if total<=threshold', plan=lambda s: 2 if s._branch else 1, tone=lambda s: 'good' if s._branch else 'bad',
                  title=lambda s: f'Divisor {s.divisor}: total {s.total}', calc=lambda s: parts1283(s, s.divisor),
                  say=lambda s: f'{s.total} is within {s.threshold}. Every smaller divisor was too small, so this is the smallest.' if s._branch else
                      f'Dividing by 1 changes nothing, and the sum is far over {s.threshold}.' if s.divisor == 1 else
                      f'Still over {s.threshold} by {s.total - s.threshold}. ' + ('The total barely moved.' if s.total - sum(up1283(x, s.divisor - 1) for x in s.nums) > -3 else 'A bigger divisor lowers the total.'))],
      facts=lambda s: [('threshold', s._args['threshold'], 'alt')],
      outro=lambda s: f'{s._result} is the answer. Each divisor was tested in turn, and there can be as many as the largest number.')

def view(s):
    top = max(s.nums); step_ = s._phase == 'step'
    d = s.divisor if step_ else s._result if s._phase == 'end' else None
    ok = step_ and s.total <= s.threshold
    mark = {d: 'good' if ok else 'bad'} if step_ else {d: 'good'} if d else {}
    return [numline('Divisors (blue can still be the answer)', 1, top, window=(s.left or 1, s.right or top), mark=mark,
                    ptr=([('try', d, 'good' if ok else 'active')] if step_ else [('answer', d, 'good')] if d else [])),
            nums1283(s, d)]
scene(1283, 'fast', view=view, start='while left<right',
      plan=['Try the middle divisor', 'Within the limit? Keep it and go lower', 'Over the limit? Go higher'],
      intro=lambda s: f'A bigger divisor never gives a bigger total. So the divisors that fail all come first and those that work all come after: binary search for the first that works.',
      steps=[step('right=divisor', plan=1, tone='good', title=lambda s: f'Divisor {s.divisor} works: total {s.total}', calc=lambda s: parts1283(s, s.divisor),
                  say=lambda s: f'The largest divisor gives the smallest total there can be, one per number. It works, so an answer exists in {s.left} to {s.right}.' if s.divisor == max(s.nums) else
                      f'{s.divisor} is the only one left standing: it is the first divisor that works.' if s.left == s.right else
                      f'{s.total} ≤ {s.threshold}, so nothing larger than {s.divisor} is needed. Keep {s.left} to {s.right}.'),
             step('left=divisor+1', plan=2, tone='bad', title=lambda s: f'Divisor {s.divisor} fails: total {s.total}', calc=lambda s: parts1283(s, s.divisor),
                  say=lambda s: f'{s.total} is over {s.threshold}, and smaller divisors only make it larger. Keep {s.left} to {s.right}.')],
      facts=lambda s: [('threshold', s._args['threshold'], 'alt')],
      outro=lambda s: f'Only {s._result} is left. Four totals were computed where counting upward needed six, and the gap widens with large numbers.')

# ---------------------------------------------------------------- 77 Combinations
def nums77(s, chosen, tok): return array('Numbers to choose from', list(range(1, s.n + 1)), index=False, mark={c - 1: tok for c in chosen})
def picks77(s): return [i + 1 for i in range(s.n) if s.mask & (1 << i)] if s.mask is not None else []
def found77(s): return chips('Combinations kept', [fmt(c) for c in s.answer or []], empty='none yet')
def view(s):
    ch = picks77(s) if s._phase == 'step' else []
    return [nums77(s, ch, 'good' if len(ch) == s.k else 'bad'), found77(s)]
def all77(s): return '{' + ', '.join(map(str, picks77(s))) + '}'
def why77(s):
    c = len(picks77(s))
    if c == s.k: return 'Exactly ' + ' and '.join(map(str, picks77(s))) + ' are switched on: the right size, so keep it.'
    if c == 0: return 'Even the empty set is generated and then thrown away.'
    if c == 1: return f'Only {picks77(s)[0]} is switched on: one number short.'
    if c > s.k: return f'{c} numbers are on, too many. ' + ('All of them together is the last pattern.' if c == s.n else 'It was built only to be rejected.')
scene(77, 'brute', view=view, start='for mask',
      plan=['Generate every subset of the numbers', 'Keep those with exactly k members', 'Sort the kept ones'],
      intro=lambda s: f'List every way to choose {s.k} of the numbers 1 to {s.n}. The direct way: switch each number on or off in every possible pattern, and keep patterns of the right size.',
      steps=[step('answer.append(', plan=1, tone='good', title=lambda s: f'{all77(s)} has {s.k}: keep', say=why77),
             step('if mask.bit_count()==k', plan=1, tone='bad', where=lambda s: not s._branch, title=lambda s: f'{all77(s)}: reject', say=why77)],
      facts=lambda s: [('n', s._args['n'], 'alt'), ('k', s._args['k'], 'alt'), ('mask', picks(s.mask or 0), 'info')],
      outro=lambda s: f'{len(s._result)} combinations, found by building all {2 ** s.n} subsets. Most of them had the wrong size or the wrong sum.')

def path77(s): return list(s.path or [])
def view(s):
    ch = path77(s) if s._phase == 'step' else []
    return [calltree('Choices explored (each box adds one number)', s, name=lambda c: 'start' if c.start == 1 and c.parent is not None and s._calls[c.parent].name != 'backtrack' else f'pick {c.start - 1}',
                     only='backtrack', skip_root=False, result=lambda c: ('', 'done' if any(o.parent == c.id for o in s._calls) else 'good')),
            nums77(s, ch, 'good' if len(ch) == s.k else 'info'), found77(s)]
scene(77, 'fast', view=view, start='backtrack(1)',
      plan=['Pick the next number, larger than the last', 'Skip picks that cannot reach size k', 'Size k: record it', 'Undo and try the next number'],
      intro=lambda s: f'Build only valid sets: pick numbers in increasing order, so no set appears twice, and stop as soon as {s.k} are picked.',
      steps=[step('if len(path)==k', plan=0, tone='move', where=lambda s: not s._branch and len(s.path) > 0, title=lambda s: f'Pick {s.path[-1]}',
                  say=lambda s: f'The next pick must be larger than 1, so 2, 3 or 4.' if s.path[-1] == 1 else
                      f'1 is finished: all its pairs are recorded. After {s.path[-1]}, only larger numbers may follow, so no pair repeats.' if s.path[-1] == 2 else
                      f'This is the last useful first pick. Starting with {s.n} would leave nothing to pair it with, so it is never tried.'),
             step('answer.append(path[:])', plan=2, tone='good', title=lambda s: f'Record {fmt(s.path)}',
                  say=lambda s: f'{s.k} numbers are chosen. Drop {s.path[-1]} and try the next one in its place.' if s.path[-1] < s.n else
                      f'{s.path[-1]} is the largest number, so nothing else can follow {s.path[0]}. Back up.')],
      facts=lambda s: [('n', s._args['n'], 'alt'), ('k', s._args['k'], 'alt')],
      outro=lambda s: f'All {len(s._result)} combinations, and every branch explored led to one. No set was built just to be thrown away.')

# ---------------------------------------------------------------- 373 K Pairs with Smallest Sums
example(373, {'nums1': [1, 4, 9], 'nums2': [2, 3, 8], 'k': 5}, [[1, 2], [1, 3], [4, 2], [4, 3], [1, 8]])
def table373(s, cells, mark):
    rows = [[cells.get((i, j)) for j in range(len(s.nums2))] for i in range(len(s.nums1))]
    return grid('Pair sums: first list down, second list across', rows, rows_head=s.nums1, cols_head=s.nums2, mark=mark)
def view(s):
    pairs = s.pairs or []
    cells = {(l, r): t for t, l, r in pairs}
    ordered = len(pairs) == len(s.nums1) * len(s.nums2) and pairs == sorted(pairs) and s._prev is not None and s._prev.pairs is not None and s._prev.pairs != pairs or s._phase == 'end'
    mark = {}
    if ordered: mark = {(l, r): 'good' for _, l, r in sorted(pairs)[:s.k]}
    elif s._phase == 'step' and pairs: mark = {(pairs[-1][1], pairs[-1][2]): 'active'}
    return [table373(s, cells, mark),
            array('All sums in sorted order', [t for t, _, _ in pairs] if ordered else [None] * (len(s.nums1) * len(s.nums2)), mark={i: 'good' for i in range(s.k)} if ordered else {}, index=False)]
scene(373, 'brute', view=view, start='for left',
      plan=['Form every pair and its sum', 'Sort all pairs by sum', 'Take the first k'],
      intro=lambda s: f'Find the {s.k} pairs, one number from each list, with the smallest sums. The direct way: form every pair, then sort them all.',
      steps=[step('pairs.append', plan=0, tone='info', title=lambda s: f'{s.a} + {s.b} = {s.a + s.b}',
                  say=lambda s: f'Start of the row for {s.a}. The sums will only grow from left to right.' if s.right == 0 else
                      f'Larger than its left neighbour, {s.a + s.nums2[s.right - 1]}. The sorted lists give that order for free, but it is not used here.' if s.right == 1 else f'That completes the row for {s.a}.'),
             step('pairs.sort()', plan=1, tone='good', title=lambda s: f'Sort all {len(s.pairs)} sums',
                  say=lambda s: f'Only the first {s.k} are needed. Computing and ordering the other {len(s.pairs) - s.k} was wasted.')],
      facts=lambda s: [('k', s._args['k'], 'alt')],
      outro='Correct, but every possible pair was built and sorted, even though only a few were asked for.')

def view(s):
    taken = []
    a, b = s.nums1, s.nums2
    for x, y in s.answer or []: taken.append((a.index(x), b.index(y)))
    front = [(l, r) for _, l, r in s.heap or []]
    cells = {(l, r): a[l] + b[r] for l, r in taken + front}
    mark = {**{c: 'info' for c in front}, **{c: 'good' for c in taken}}
    return [table373(s, cells, mark),
            heap('Min-heap of candidates, smallest sum on top', s.heap or [], show=lambda t: f'{a[t[1]]}+{b[t[2]]}', mark={0: 'active'} if s.heap else {}),
            chips('Answer pairs', [f'({x}, {y})' for x, y in s.answer or []], empty='none yet')]
scene(373, 'fast', view=view, start='while heap',
      plan=['Start with the first pair of each row', 'Pop the smallest candidate', 'Push the next pair in that row'],
      intro=lambda s: f'{s.k} pairs are wanted. Sums grow along each row, so only the first unused pair of a row can be next. A heap holds just those.',
      steps=[step('answer.append', plan=1, tone='good', title=lambda s: f'Take {s.answer[-1][0]} + {s.answer[-1][1]} = {sum(s.answer[-1])}',
                  say=lambda s: 'It was on top of the heap, so no remaining pair anywhere is smaller.' if len(s.answer) == 1 else
                      f'The row for {s.answer[-1][0]} wins again over the other candidates.' if s.answer[-2][0] == s.answer[-1][0] else
                      f'The smallest candidate now comes from the row for {s.answer[-1][0]}.' if len(s.answer) < s.k else f'This is pair number {s.k}, so the search stops.'),
             step('heapq.heappush(heap,', plan=2, tone='info', title=lambda s: f'Add {s.nums1[s.left]} + {s.nums2[s.right + 1]} = {s.nums1[s.left] + s.nums2[s.right + 1]}',
                  say=lambda s: f'{s.nums1[s.left]} + {s.nums2[s.right]} was just used, so {s.nums1[s.left]} + {s.nums2[s.right + 1]} now represents that row.')],
      facts=lambda s: [('k', s._args['k'], 'alt')],
      outro='Blank cells were never computed. The heap held at most one candidate per row.')

# ---------------------------------------------------------------- 378 Kth Smallest in a Sorted Matrix
def view(s):
    n = len(s.matrix); vals = s.values or []
    done = len(vals) // n
    srt = len(vals) == n * n and vals == sorted(vals) and s._prev is not None and (s._prev.values or []) != vals or (s._phase == 'step' and s._prev is not None and s._prev.values == vals) or s._phase == 'end'
    mark = {(r, c): 'done' for r in range(done) for c in range(n)}
    if s._phase == 'step' and s.row is not None and not srt: mark.update({(done - 1, c): 'active' for c in range(n)})
    am = {s.k - 1: 'good'} if s._phase == 'end' or (s._phase == 'step' and s._prev is not None and s._prev.values == vals) else {}
    return [grid('Matrix: rows and columns both increase', s.matrix, mark=mark, axis=False),
            array('One long list of the values (rank shown below)', vals + [None] * (n * n - len(vals)), mark=am, heads=range(1, n * n + 1))]
scene(378, 'brute', view=view, start='for row',
      plan=['Copy every value into one list', 'Sort the list', 'Read position k'],
      intro=lambda s: f'Find the value of rank {s.k} when all entries are put in order. The direct way ignores the structure: collect everything and sort.',
      steps=[step('values.extend', plan=0, tone='info', title=lambda s: f'Copy row {fmt(s.row)}',
                  say=lambda s: 'The row is already in order by itself.' if len(s.values) == len(s.matrix) else
                      f'{s.row[0]} is smaller than the {max(s.values[:-len(s.row)])} copied before it, so the list is out of order.' if s.row[0] < max(s.values[:-len(s.row)]) else f'Its values start at {s.row[0]}, not below anything copied so far.'),
             step('values.sort()', plan=1, tone='move', title=lambda s: f'Sort all {len(s.values)} values',
                  say='Sorting puts every value in its rank, including all the ranks nobody asked for.'),
             step('return values[k-1]', plan=2, tone='good', before=True, title=lambda s: f'Rank {s.k} is {s.values[s.k - 1]}', say='Read that one position and discard the rest of the work.')],
      facts=lambda s: [('k', s._args['k'], 'alt')],
      outro='It works, but it copies and sorts every cell and never uses the fact that the columns are sorted too.')

def view(s):
    n = len(s.matrix); m = s.matrix
    low, high = m[0][0], m[-1][-1]
    walking = s._sub == 'walk'
    mid = s.mid if s._phase == 'step' else None
    mark = {}
    if walking:
        mark = {(r, c): 'good' for c in range(s.col) for r in range(n) if m[r][c] <= mid}
        mark.update({(r, c): 'bad' for r in range(s.row + 1, n) for c in range(n) if m[r][c] > mid})
        if (s.count or 0) > (s._prev.count or 0): mark.update({(r, s.col): 'good' for r in range(s.row + 1)})
        elif s.row >= 0: mark[s.row, s.col] = 'active'
    elif s._sub == 'guess': mark = {}
    elif mid is not None: mark = {(r, c): 'good' if m[r][c] <= mid else 'bad' for r in range(n) for c in range(n)}
    elif s._phase == 'end': mark = {(r, c): 'good' for r in range(n) for c in range(n) if m[r][c] == s._result}
    return [grid('Matrix (green: at most the guess; red: larger)', m, mark=mark, axis=False),
            numline('Possible answer values (blue still open)', low, high, window=(s.left if s.left is not None else low, s.right if s.right is not None else high),
                    mark={mid: 'active'} if mid is not None else {s._result: 'good'} if s._phase == 'end' else {},
                    ptr=[('middle', mid, 'active')] if mid is not None else [('answer', s._result, 'good')] if s._phase == 'end' else [])]
scene(378, 'fast', view=view, start='while left<right',
      plan=['Guess a middle value', 'Count entries ≤ the guess with a staircase walk', 'Fewer than k? The answer is larger', 'Otherwise the guess or something smaller'],
      intro=lambda s: f'Search over values, not positions. For any guess, walk from the bottom-left corner to count the entries at most the guess. The answer is the smallest value whose count reaches {s.k}.',
      steps=[step('count=0', plan=0, tone='info', expand=lambda s: ['guess'], title=lambda s: f'Guess the value {s.mid}',
                  calc=lambda s: f'({s.left} + {s.right}) ÷ 2' + ('' if (s.left + s.right) % 2 == 0 else ', rounded down') + f' = {s.mid}',
                  say=lambda s: f'The answer lies from {s.left} to {s.right}, so guess the middle. How many entries are at most {s.mid}? Start counting at the bottom-left corner.'),
             step('count+=row+1', plan=1, tone='good', expand=lambda s: ['walk'], title=lambda s: f'{s.matrix[s.row][s.col]} ≤ {s.mid}: add {s.row + 1}',
                  calc=lambda s: f'count = {s.count}',
                  say=lambda s: (f'{s.matrix[s.row][s.col]} is in the top row, so its column adds just 1.' if s.row == 0 else
                      f'{s.matrix[s.row][s.col]} is at most {s.mid}, so ' + ('both entries' if s.row == 1 else f'all {s.row + 1} entries') + ' from it upward are too.') +
                      (' No column is left: the count is complete.' if s.col == len(s.matrix) - 1 else ' Move right.')),
             step('row-=1', plan=1, tone='bad', expand=lambda s: ['walk'], title=lambda s: f'{s.matrix[s.row + 1][s.col]} > {s.mid}: move up',
                  calc=lambda s: f'count = {s.count}',
                  say=lambda s: f'{s.matrix[s.row + 1][s.col]} is larger than {s.mid}, and so is everything right of it in that row. ' +
                      ('No row is left: the count is complete.' if s.row < 0 else f'Go up with {s.count} counted so far.')),
             step('left=mid+1', plan=2, tone='bad', title=lambda s: f'Only {s.count} are ≤ {s.mid}', calc=lambda s: f'{s.count} < {s.k}: keep {s.left} to {s.right}',
                  say=lambda s: f'Rank {s.k} must be a value above {s.mid}.' if s.mid == (s.matrix[0][0] + s.matrix[-1][-1]) // 2 else f'Still short of {s.k} entries, so everything up to {s.mid} is ruled out. The guess need not be in the matrix.' if not any(s.mid in r for r in s.matrix) else f'Even counting {s.mid} itself there are too few.'),
             step('right=mid', plan=3, tone='good', title=lambda s: f'{s.count} entries are ≤ {s.mid}: enough', calc=lambda s: f'{s.count} ≥ {s.k}: keep {s.left} to {s.right}',
                  say=lambda s: f'{s.mid} may be larger than needed, so keep it and look lower.' if s.left < s.right else f'Nothing lower is left. {s.mid} is the first value whose count reaches {s.k}.')],
      facts=lambda s: [('k', s._args['k'], 'alt'), ('count', s.count, 'info')],
      outro=lambda s: f'The range closed on {s._result}, which is in the matrix because the count only jumps at matrix values. Each count took one short walk.')

# ---------------------------------------------------------------- 719 K-th Smallest Pair Distance
example(719, {'nums': [9, 1, 4, 6], 'k': 4}, 5)
def view(s):
    done = s.distances or []
    srt = s._phase == 'end' or (s._phase == 'step' and s._prev is not None and s._prev.distances is not None and len(s._prev.distances) == len(done) and done)
    total = len(s.nums) * (len(s.nums) - 1) // 2
    pick = {s.left: 'active', s.right: 'active'} if s._phase == 'step' and not srt else {}
    return [array('Numbers', s.nums, ptr=[('left', s.left, 'active'), ('right', s.right, 'active')] if len(pick) == 2 and s._phase == 'step' else [], mark=pick),
            array('Pair distances (sorted in the last step)', done + [None] * (total - len(done)), heads=range(1, total + 1),
                  mark={s.k - 1: 'good'} if srt else {len(done) - 1: 'active'} if done else {})]
scene(719, 'brute', view=view, start='for left',
      gap=lambda s: f'The last position holds {s.nums[-1]}. It has no number to its right, so it adds no pair.',
      plan=['Measure every pair', 'Sort the distances', 'Read position k'],
      intro=lambda s: f'Among all pairs, find the distance that ranks {s.k} from the smallest. The direct way: measure every pair and sort the results.',
      steps=[step('distances.append', plan=0, tone='info', title=lambda s: f'{s.nums[s.left]} and {s.nums[s.right]}: {s.distances[-1]} apart',
                  calc=lambda s: f'|{s.nums[s.left]} − {s.nums[s.right]}| = {s.distances[-1]}',
                  say=lambda s: 'All pairs are measured.' if s.left == len(s.nums) - 2 else f'First partner of {s.nums[s.left]}.' if s.right == s.left + 1 else f'Another partner for {s.nums[s.left]}.' if s.right < len(s.nums) - 1 else f'Last partner of {s.nums[s.left]}. Move to the next number.'),
             step('distances.sort()', plan=1, tone='good', title=lambda s: f'Sorted: rank {s.k} is {s.distances[s.k - 1]}',
                  say=lambda s: f'All {len(s.distances)} distances had to be stored and ordered to read one of them.')],
      facts=lambda s: [('k', s._args['k'], 'alt')],
      outro='But every pair was built and stored just to read off one distance.')

def view(s):
    top = max(s.nums) - min(s.nums); step_ = s._phase == 'step' and s.mid is not None
    low, high = s.low if s.low is not None else 0, s.high if s.high is not None else top
    counting = s._sub == 'count'
    mid = s.mid if step_ else None
    mark = {s.right: 'active'} if counting else {}
    return [array('Numbers (window: partners for the right end)', s.nums, mark=mark,
                  window=(s.left, s.right) if counting else None, ptr=[('left', s.left, 'info'), ('right', s.right, 'active')] if counting else []),
            numline('Possible answer distances (blue still open)', 0, top, window=(low, high), mark={mid: 'active'} if step_ else {s._result: 'good'} if s._phase == 'end' else {},
                    ptr=[('limit', mid, 'active')] if step_ else [('answer', s._result, 'good')] if s._phase == 'end' else [])]
scene(719, 'fast', view=view, start='nums=sorted',
      plan=['Guess a distance limit', 'Count pairs within it using a window', 'Fewer than k? Go larger', 'Otherwise keep it and go smaller'],
      intro=lambda s: f'Do not list distances. Guess a limit and count the pairs within it: in sorted order, a sliding window does that in one pass. Then binary search for the smallest limit with at least {s.k} pairs.',
      steps=[step('nums=sorted', plan=0, tone='move', title='Sort the numbers', say='Now the partners close enough to a number always stand right before it, so one window can hold them.'),
             step('count=0', plan=0, tone='info', expand=lambda s: ['guess'], title=lambda s: f'Guess the limit {s.mid}',
                  calc=lambda s: f'({s.low} + {s.high}) ÷ 2' + ('' if (s.low + s.high) % 2 == 0 else ', rounded down') + f' = {s.mid}',
                  say=lambda s: f'The answer lies from {s.low} to {s.high}, so guess the middle. How many pairs are at most {s.mid} apart?'),
             step('left+=1', plan=1, tone='bad', expand=lambda s: ['count'],
                  title=lambda s: f'Exclude {s.nums[s.left - 1]} for right end {s.number}',
                  calc=lambda s: f'{s.number} − {s.nums[s.left - 1]} > {s.mid}',
                  say=lambda s: f'Move the left end to {s.nums[s.left]}. The removed endpoint is too far from {s.number} and will also be too far from later right ends.'),
             step('count+=right-left', plan=1, tone='info', expand=lambda s: ['count'],
                  title=lambda s: f'Right end {s.nums[s.right]}: {s.right - s.left} ' + ('partner' if s.right - s.left == 1 else 'partners'),
                  calc=lambda s: f'{s.nums[s.right]} − {s.nums[s.left]} = {s.nums[s.right] - s.nums[s.left]} ≤ {s.mid}; count {s.count}',
                  say=lambda s: f'Counting for limit {s.mid} starts at {s.nums[0]}, which has nothing on its left to pair with.' if s.right == 0 else
                      f'The window contains only {s.number}, so it adds no pair.' if s.left == s.right else
                      f'{s.number} pairs with {s.nums[s.left]}, the only other number in the window.' if s.right - s.left == 1 else
                      f'{s.number} pairs with every earlier number in the window, from {s.nums[s.left]} through {s.nums[s.right - 1]}.'),
             step('low=mid+1', plan=2, tone='bad', title=lambda s: f'Limit {s.mid}: only {s.count} pairs', calc=lambda s: f'{s.count} < {s.k}: keep {s.low} to {s.high}',
                  say=lambda s: f'Distance number {s.k} must be larger than {s.mid}.'),
             step('high=mid', plan=3, tone='good', title=lambda s: f'Limit {s.mid}: {s.count} pairs, enough', calc=lambda s: f'{s.count} ≥ {s.k}: keep {s.low} to {s.high}',
                  say=lambda s: f'The answer is {s.mid} or smaller.' if s.low < s.high else f'A limit below {s.mid} was already too small, so {s.mid} is the answer.')],
      facts=lambda s: [('k', s._args['k'], 'alt'), ('count', s.count, 'info')],
      outro=lambda s: f'The answer is {s._result}. Only counts were kept, never the list of distances.')
