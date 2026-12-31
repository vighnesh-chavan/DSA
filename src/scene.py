"""Scene engine: turns a real execution into authored, logic-level teaching frames.

A *scene* says, for one approach of one lesson:
  - which moments of the execution are worth a frame (``step(at=...)``),
  - what the learner should see at that moment (``view``), and
  - what was decided and why (``title`` / ``calc`` / ``say``).

The Python solution is executed for real; every callback receives a read-only
snapshot ``s`` of its live state, so the picture can never disagree with the code.
Nothing about source lines is ever sent to the page. See SCENES.md for the guide.
"""
import re
from pointer_names import ARROWS, POINTER_NAMES
import ast, copy, dis, math, random, sys
from collections import deque, defaultdict
from fractions import Fraction
import structures as st

SCENES = {}          # (id, 'brute'|'fast') -> dict
EXAMPLES = {}        # id -> (args, expected)

TOKENS = {'active', 'good', 'bad', 'info', 'alt', 'pink', 'done', 'dim', 'plain'}


# ---------------------------------------------------------------- snapshots
class Node:
    """Immutable picture of one list/tree/graph node at one moment."""
    __slots__ = ('id', '_w', '_d')

    def __init__(self, uid, world, data):
        object.__setattr__(self, 'id', uid)
        object.__setattr__(self, '_w', world)
        object.__setattr__(self, '_d', data)

    def __getattr__(self, k):
        d = object.__getattribute__(self, '_d')
        if k not in d:
            return None
        v = d[k]
        w = object.__getattribute__(self, '_w')
        if isinstance(v, _Ptr):
            return w.get(v.uid)
        if isinstance(v, list):
            return [w.get(x.uid) if isinstance(x, _Ptr) else x for x in v]
        return v

    def __eq__(self, o): return isinstance(o, Node) and o.id == self.id
    def __hash__(self): return hash(self.id)
    def __repr__(self): return f'<{self.id}:{self.val}>'


class _Ptr:
    __slots__ = ('uid',)
    def __init__(self, uid): self.uid = uid


_NODE_TYPES = (st.ListNode, st.TreeNode, st.GraphNode)


def _world():
    w = {}
    def enc(v):
        if isinstance(v, _NODE_TYPES): return _Ptr(v.uid)
        if isinstance(v, (list, tuple)): return [enc(x) for x in v]
        return v
    for cls in _NODE_TYPES:
        for n in cls.registry:
            w[n.uid] = Node(n.uid, w, {k: enc(v) for k, v in vars(n).items()})
    return w


class Obj(dict):
    """Snapshot of an object defined inside a lesson; fields by attribute."""
    def __getattr__(self, k): return self.get(k)


_SKIP = object()


def _snap(v, w, depth=0):
    if v is None or isinstance(v, (bool, int, float, str, Fraction)): return v
    if isinstance(v, _NODE_TYPES): return w.get(v.uid)
    if depth > 40: return _SKIP
    if isinstance(v, (list, deque)): return [_none(_snap(x, w, depth + 1)) for x in v]
    if isinstance(v, tuple): return tuple(_none(_snap(x, w, depth + 1)) for x in v)
    if isinstance(v, (set, frozenset)): return {_hash(_snap(x, w, depth + 1)) for x in v}
    if isinstance(v, dict): return {_hash(_snap(k, w, depth + 1)): _none(_snap(x, w, depth + 1)) for k, x in v.items()}
    if callable(v) or hasattr(v, '__next__') or isinstance(v, type(random)): return _SKIP
    if hasattr(v, '__dict__'):
        return Obj({k: _none(_snap(x, w, depth + 1)) for k, x in vars(v).items()})
    return _SKIP


def _none(v): return None if v is _SKIP else v
def _hash(v): return v if getattr(v, '__hash__', None) and not isinstance(v, Obj) else repr(v)


class Call:
    """One function call: id, parent, name, args (at entry), live, done, ret."""
    def __init__(self, id, parent, name, args):
        self.id, self.parent, self.name, self.args = id, parent, name, args
        self.done, self.ret = False, None
    def __getattr__(self, k):
        if k.startswith('__'): raise AttributeError(k)
        return self.__dict__.get('args', {}).get(k)


def single_pointer(init, name):
    """Was this argument a node when the run began, such as a list head?"""
    return isinstance(init and init[name], Node)


def live_variables(s):
    """The code's own variables and what they hold now; containers show their size."""
    single, sized = [], []
    dummies = [v.id for name, v in s._vars.items() if 'dummy' in name and isinstance(v, Node)]
    for name, v in s._vars.items():
        if name.startswith('_') or name in s._stale or name in ('dr', 'dc') or name == 'answer' and not isinstance(v, (bool, int, float)): continue
        if name == 'operation' and isinstance(v, (list, tuple)): continue  # already drawn as the current call
        if isinstance(v, Fraction): v = float(v)
        given = ['input'] if name in s._args else []
        if given and not isinstance(v, Node) and not (v is None and single_pointer(s._init, name)): continue
        if v is None: single.append([name, 'None', 'info'] + given); continue
        if v == '': single.append([name, '""', 'info'])
        elif isinstance(v, (bool, int, float, str)): single.append([name, fmt(v), 'info'])
        elif isinstance(v, tuple) and 0 < len(v) < 5 and all(isinstance(x, (bool, int, float, str)) for x in v):
            single.append([name, '(' + ', '.join(map(fmt, v)) + ')', 'info'])
        elif isinstance(v, (Node, Obj)):
            if isinstance(v, Node) and v.id in dummies: single.append([name, 'dummy', 'info'] + given)
            elif v.val is not None: single.append([name, f'node {fmt(v.val)}', 'info'] + given)
        elif isinstance(v, (list, dict, set, tuple)):
            size = size_of(v)
            sized.append([name, size, 'alt'])
    return sized + single


def value_cards(live, limit=5, always=()):
    """Choose the same few variables for a whole walkthrough, preferring those that change."""
    seen = {}
    for cards in live:
        for name, value, *_ in cards: seen.setdefault(name, set()).add(value)
    # An input counts as a variable only when the code moves it, such as a list head used as a pointer.
    live = [[card[:3] for card in cards if len(seen[card[0]]) > 1 or len(card) == 3 and not card[0].startswith('head')] for cards in live]
    values = {}
    for cards in live:
        for name, value, tone in cards: values.setdefault((tone, name), []).append(value)
    names = sorted(values, key=lambda k: (k[1] not in always, len(set(values[k])) == 1, k[0] != 'alt', list(values).index(k)))
    # Variables of different phases may each get a place, as long as no single step shows too many.
    keep, both = set(), {a: b for pair in (('row', 'col'), ('r', 'c'), ('nr', 'nc')) for a, b in (pair, pair[::-1])}
    for tone, name in sorted(names, key=lambda k: (k[1] not in always, k[0] != 'alt')):
        unit = {name, both.get(name, name)}  # half of a cell position says little
        shown = [[card for card in cards if card[0] in keep | unit] for cards in live if any(card[0] == name for card in cards)]
        if name in keep or max(map(len, shown)) > limit or max(sum(card[2] == 'alt' for card in cards) for cards in shown) > 3: continue
        keep |= unit
    return [[card for card in cards if card[0] in keep] for cards in live]


class State:
    """Live variables by attribute; anything not yet assigned reads as None.

    Metadata uses a leading underscore: _args (original input), _prev (state of
    the previous frame), _init (state before anything ran), _branch (did the
    condition hold), _ret (value being returned), _result (final answer),
    _phase ('start'|'step'|'end'), _calls, _call (current call), _nodes, _sub.
    """
    def __init__(self, vars, **meta):
        self.__dict__['_vars'] = vars
        self.__dict__.update(dict(_args={}, _prev=None, _init=None, _branch=None, _ret=None, _result=None,
                                  _phase='step', _stale=frozenset(), _calls=[], _call=None, _nodes={}, _sub=None, _n=0))
        self.__dict__.update(meta)
    def __getattr__(self, k):
        if k.startswith('__'): raise AttributeError(k)
        return self.__dict__['_vars'].get(k)
    def __getitem__(self, k): return self.__dict__['_vars'].get(k)
    def has(self, *names): return all(self[n] is not None for n in names)
    def clone(self, **meta):
        d = dict(self.__dict__); v = d.pop('_vars'); d.update(meta)
        return State(v, **d)


# ---------------------------------------------------------------- authoring API
def step(at, title, say='', calc=None, plan=None, tone=None, where=None, before=False, expand=None):
    """A teaching moment. Text arguments are strings or functions of the state.

    at      start of the source statement that completes the action (spaces ignored)
    before  snapshot just before the statement runs instead of just after
    where   keep the frame only when this returns true
    expand  function returning a list; one frame per item, available as s._sub
    plan    index of the highlighted item in the scene's plan
    tone    'good' | 'bad' | 'move' | 'info' (colours the headline)
    """
    return dict(at=at, title=title, say=say, calc=calc, plan=plan, tone=tone, where=where, before=before, expand=expand)


def tag(name, where=None):
    """A ``where`` that also labels the frame, readable as s._tag, for views that depend on the step."""
    def check(s):
        if where and not where(s): return False
        s.__dict__['_tag'] = name
        return True
    return check


def size_of(v):
    """How full a container is; the size is what shows whether space grows."""
    inner = list(v.values() if isinstance(v, dict) else v)
    if inner and all(isinstance(x, (list, dict, set)) for x in inner):
        held = sum(map(len, inner)); box = 'key' if isinstance(v, dict) else 'set' if isinstance(inner[0], set) else 'list'
        return f'{len(v)} {box}' + ('' if len(v) == 1 else 's') + f', {held} value' + ('' if held == 1 else 's')
    return f'{len(v)} ' + ('entry' if len(v) == 1 else 'entries')


def picks(mask, start=0, none='picks nothing', word='picks'):
    """A bit mask as the positions it selects, which is what a learner needs from it."""
    if mask is None: return None
    at = [str(i + start) for i in range(mask.bit_length()) if mask >> i & 1]
    return f'{word} {", ".join(at)}' if at else none


def cards(s, names, **values):
    """Value cards for exactly these code variables, in this order, as 'k:alt left right:good'.

    A variable the code has not set yet, or whose loop is over, is left out. Containers show their size.
    values: a clearer text for a variable at this moment; None leaves its card out.
    """
    if s._phase == 'end': return []
    out = []
    for item in names.split():
        name, _, tone = item.partition(':')
        if s._phase == 'start' and name not in s._args: continue
        if name in values: v = values[name]
        elif name in s._stale: continue
        else:
            v = s[name]
            if v is None and name in s._vars and s._phase == 'step': v = 'None'
            elif isinstance(v, (list, dict, set, tuple)): v, tone = size_of(v), tone or 'alt'
            elif isinstance(v, Node): v = 'dummy' if s.dummy is not None and v == s.dummy else f'node {fmt(v.val)}'
        if v is None: continue
        out.append(('=' + name, '""' if v == '' else v, tone or 'info'))
    shown = {card[0][1:] for card in out}
    return out + [(name, 'hidden') for name in s._vars if name not in shown and s._phase == 'step']


def scene(id, kind, steps, view, plan, intro, outro, facts=None, start=None, condense=None, gap=None, routine=None):
    """Register a scene. ``kind`` is 'brute' or 'fast'.

    start     source statement before which the opening snapshot is taken
              (default: before the first statement, only the input exists)
    condense  (head, tail): when there are more frames, keep that many from each end.
              An optional third entry takes the omitted frames and describes their work.
    gap       function of the state, called when loop passes ran since the previous frame without
              being drawn. s._gap lists them as (loop source, {variable: value}). Return the
              sentence shown to the learner: what was tried in between, and why it did not matter
    routine   {start of a loop statement: reason}. Loops whose passes are not separate attempts,
              because one step describes them as a whole. The reason is for reviewers
    """
    assert kind in ('brute', 'fast') and (id, kind) not in SCENES, (id, kind)
    SCENES[id, kind] = dict(steps=steps, view=view, plan=plan, intro=intro, outro=outro, facts=facts,
                            start=start, condense=condense, gap=gap, routine=routine or {})


def example(id, args, expected):
    """Replace the default input. The previous one is kept as a test case."""
    EXAMPLES[id] = (args, expected)


def fmt(v):
    """Human text for a value."""
    if isinstance(v, bool) or v is None: return str(v)
    if isinstance(v, Node): return fmt(v.val)
    if isinstance(v, float):
        if math.isinf(v): return '∞' if v > 0 else '−∞'
        return f'{v:.4f}'.rstrip('0').rstrip('.') if v != int(v) else str(int(v))
    if isinstance(v, int): return str(v).replace('-', '−')
    if isinstance(v, str): return v
    if isinstance(v, (list, tuple)): return ('[%s]' if isinstance(v, list) else '(%s)') % ', '.join(fmt(x) if x != '' else '""' for x in v)
    if isinstance(v, (set, frozenset)): return '{%s}' % ', '.join(map(fmt, sorted(v, key=repr)))
    if isinstance(v, dict): return ', '.join(f'{fmt(k)}: {fmt(x)}' for k, x in v.items())
    return str(v)


def chain(node, limit=60):
    """Nodes reached by following next, stopping at None or a repeat."""
    out, seen = [], set()
    while node is not None and node.id not in seen and len(out) < limit:
        seen.add(node.id); out.append(node); node = node.next
    return out


# ---------------------------------------------------------------- panels
def _marks(mark, key=lambda k: k):
    out = {}
    for k, t in (mark or {}).items():
        if k is None or t is None: continue
        for x in (k if isinstance(k, range) else [k]):
            assert t in TOKENS, f'unknown token {t!r}'
            out[key(x)] = t
    return out


def _ptrs(ptr, conv=lambda x: x):
    """[(name, target, token)] with missing targets dropped."""
    out = []
    for name, target, *tok in ptr or []:
        if target is None: continue
        tok = tok[0] if tok else 'active'
        assert tok in TOKENS, f'unknown token {tok!r}'
        out.append([name, conv(target), tok])
    return out


def _panel(t, label, side, **kw):
    return dict({'t': t, 'label': label, 'side': bool(side)}, **{k: v for k, v in kw.items() if k in ('v', 'rows', 'nodes', 'e', 'xy') or v is not None and v != {} and v != []})


def span(a, b, token='info'):
    """Marks for positions a..b inclusive (empty when undefined)."""
    if a is None or b is None: return {}
    return {i: token for i in range(a, b + 1)}


def array(label, values, ptr=None, mark=None, window=None, arcs=None, index=True, ends=False, side=False, small=False, heads=None, plain=False):
    """Row of cells. ptr=[(name, index, token)], mark={index: token},
    window=(l, r, token?) shaded band, arcs=[(i, j, token, text?)], plain=True draws them without arrowheads,
    ends=True reserves slots for pointers at -1 and n, heads=custom index labels."""
    values = list(values if values is not None else [])
    win = None
    if window and window[0] is not None and window[1] is not None and window[0] <= window[1]:
        win = [window[0], window[1], window[2] if len(window) > 2 else 'info']
    return _panel('array', label, side, v=[fmt(x) if x is not None else '' for x in values], ptr=_ptrs(ptr), mark=_marks(mark, str),
                  win=win, arcs=[[a, b, t[0] if t else 'info', fmt(t[1]) if len(t) > 1 else ''] for a, b, *t in arcs or []], plain=1 if plain else None,
                  idx=None if index else 0, ends=1 if ends else None, small=1 if small else None,
                  heads=[fmt(h) for h in heads] if heads is not None else None)


def bars(label, values, ptr=None, mark=None, water=None, box=None, level=None, thin=False, side=False):
    """Vertical bars. water={index: level} fills above a bar up to level;
    box=(l, r, height, token, text) draws a filled rectangle from bar l to bar r;
    thin=True draws walls (box spans wall to wall); level=(y, text) is a guide line."""
    return _panel('bars', label, side, v=list(values), ptr=_ptrs(ptr), mark=_marks(mark, str), thin=1 if thin else None,
                  water={str(k): v if isinstance(v, (list, tuple)) else [v, 'info'] for k, v in (water or {}).items()},
                  box=list(box) if box and box[0] is not None and box[1] is not None else None,
                  level=list(level) if level and level[0] is not None else None)


def grid(label, rows, mark=None, ptr=None, rows_head=None, cols_head=None, arrows=None, blocks=None, axis=True, side=False, cell=None, plain=False):
    """Matrix or DP table. None cells render as not computed yet.
    mark={(r, c): token}, arrows=[((r, c), (r, c), token)], blocks=3 for Sudoku lines, cell=largest cell size in px,
    plain=True draws the arrows as lines, for links that hold both ways."""
    return _panel('grid', label, side, v=[[None if x is None else fmt(x) for x in row] for row in rows or []],
                  mark=_marks(mark, lambda k: f'{k[0]},{k[1]}'), ptr=[[n, list(t), k] for n, t, k in _ptrs(ptr)],
                  rh=[fmt(x) for x in rows_head] if rows_head is not None else None,
                  ch=[fmt(x) for x in cols_head] if cols_head is not None else None,
                  arrows=[[list(a), list(b), t[0] if t else 'info'] for a, b, *t in arrows or [] if a and b],
                  blocks=blocks, axis=None if axis else 0, cell=cell, plain=1 if plain else None)


def linked(label, s, rows=None, ptr=None, mark=None, none=None, left_none=False, dummy=None, fields=('next',), changed=True, side=False, sub=None, text=None, hide=None, fresh=None, null_random=False, tight=False):
    """Linked list(s) with the real references.

    rows       list of lists of nodes fixing where each node is drawn (keep it stable;
               usually chain(s._init.head)). New nodes are placed automatically.
    ptr        [(name, node_or_None, token)]; a None target is drawn at a None box
    none       {'prev': 'left'} chooses which None box a null pointer uses
    left_none  reserve a None box on the left (needed for reversals)
    fields     which references to draw: 'next', 'prev', 'random'
    text       {node: label} to tell a copy (7′) from its original (7)
    hide       {node: fields} references the code has not set yet, so no arrow is drawn
    fresh      {node: field} the reference set by this step, highlighted even when it stays None
    null_random  draw an empty random reference as an arrow to None
    tight      smaller gaps on a phone, for lists of up to five nodes
    """
    init = s._init or s
    if rows is None:
        rows, seen = [], set()
        for k, v in init._vars.items():
            for h in (v if isinstance(v, list) else [v]):
                if isinstance(h, Node) and h.id not in seen:
                    c = [n for n in chain(h) if n.id not in seen]
                    seen.update(n.id for n in c); rows.append(c)
    rows = [[n for n in r if n is not None] for r in rows]
    placed = {n.id for r in rows for n in r}
    dummy = dummy or s.dummy
    if isinstance(dummy, Node) and dummy.id not in placed:
        if rows: rows[0] = [dummy] + rows[0]
        else: rows = [[dummy]]
        placed.add(dummy.id)
    extra, todo = [], [t for _, t, *_ in ptr or [] if isinstance(t, Node)]
    while todo:
        for n in chain(todo.pop(0)):
            if n.id not in placed: placed.add(n.id); extra.append(n)
    if extra: rows = rows + [extra]
    live = s._nodes
    old = s._prev._nodes if s._prev else live
    out = []
    for r in rows:
        row = []
        for n in r:
            n = live.get(n.id, n); links = {}
            for f in fields:
                if f in (hide or {}).get(n, ()): continue
                d = getattr(n, f); links[f] = d.id if d is not None else None
            o = old.get(n.id)
            chg = [f for f in links if f == (fresh or {}).get(n) or changed and fresh is None and o is not None and (getattr(o, f).id if getattr(o, f) is not None else None) != links[f]]
            row.append(dict({'id': n.id, 'v': 'dummy' if isinstance(dummy, Node) and n.id == dummy.id else (f'{fmt(n.key)}:{fmt(n.val)}' if n.key is not None else (text or {}).get(n) or fmt(n.val)), 'l': links}, **({'chg': chg} if chg else {})))
        if row: out.append(row)
    ring = None
    if len(out) == 1 and fields == ('next',):
        ids = [n['id'] for n in out[0]]; last = out[0][-1]['l'].get('next')
        if last in ids and len(ids) > 1 and rows[0][-1].next is not None and not isinstance(dummy, Node) and all(a['l']['next'] == b['id'] for a, b in zip(out[0], out[0][1:])): ring = ids.index(last)
    P, N = [], []
    for name, target, *tok in ptr or []:
        tok = tok[0] if tok else 'active'; assert tok in TOKENS
        if target is None: N.append([name, (none or {}).get(name, 'right'), tok])
        elif isinstance(target, Node): P.append([name, target.id, tok])
    return _panel('linked', label, side, rows=out, ptr=P, nptr=N, mark=_marks({(k.id if isinstance(k, Node) else k): t for k, t in (mark or {}).items() if k is not None}),
                  ln=1 if left_none else None, ring=ring, nr=1 if null_random else None, tight=1 if tight else None, sub={(k.id if isinstance(k, Node) else k): fmt(v) for k, v in (sub or {}).items()})


def addresses(nodes, letter='A'):
    """A short made-up memory address for each node: A1, A2, ... Used wherever code stores or compares nodes themselves."""
    return {n: f'{letter}{i}' for i, n in enumerate(nodes, 1)}


def pairs(label, s, originals, copies, ptr=None, hot=None, hide=None, link=False, quiet=False, mark=None, addr=None):
    """Each original with its copy straight below it. Nodes stay put, so only arrows change.

    hot    {(node, field): token} the arrows this step follows or sets
    hide   {node: fields} references the code has not set yet
    link   dotted line from an original to its copy, for a map that pairs them
    quiet  fade the random arrows this step does not use
    addr   {node: address} written inside each node, for a map that stores nodes and not values
    """
    def row(nodes, tick):
        out = []
        for n in nodes:
            n = s._nodes.get(n.id, n); far = lambda f: getattr(getattr(n, f), 'id', None)
            out.append({'id': n.id, 'v': fmt(n.val) + tick, 'l': {f: far(f) for f in ('next', 'random') if f not in (hide or {}).get(n, ())}, **({'a': addr[n]} if addr else {})})
        return out
    return _panel('pairs', label, False, rows=[row(originals, ''), row(copies, '′')], ptr=[[name, n.id, t] for name, n, t in ptr or [] if n is not None],
                  hot={f'{n.id}.{f}': t for (n, f), t in (hot or {}).items()}, link=1 if link else None, quiet=1 if quiet else None, mark={n.id: t for n, t in (mark or {}).items()})


def tree(label, root, ptr=None, mark=None, sub=None, side=False, links=False, roots=None):
    """Binary tree from a root node (or roots=[...] for several).
    mark/sub are keyed by node; links=True also draws ``next`` references."""
    nodes, seen = [], set()
    def walk(n):
        if n is None or n.id in seen: return
        seen.add(n.id)
        walk(n.left); walk(n.right)
        nodes.append({'id': n.id, 'v': fmt(n.val), 'l': n.left.id if n.left else None, 'r': n.right.id if n.right else None,
                      **({'n': n.next.id} if links and n.next else {})})
    tops = [r for r in (roots or [root]) if r is not None]
    for r in tops: walk(r)
    key = lambda k: k.id if isinstance(k, Node) else k
    return _panel('tree', label, side, nodes=nodes, roots=[r.id for r in tops], ptr=[p for p in _ptrs(ptr, key) if p[1] in seen],
                  mark={k: t for k, t in _marks({key(k): t for k, t in (mark or {}).items() if k is not None}).items() if k in seen},
                  sub={key(k): fmt(v) for k, v in (sub or {}).items() if k is not None and key(k) in seen and v is not None})


def nary(label, nodes, side=False):
    """General tree. nodes=[(id, parent_or_None, text, token?, edge_text?)] in draw order."""
    return _panel('nary', label, side, nodes=[[str(i), None if p is None else str(p), fmt(t), r[0] if r and r[0] else 'plain', fmt(r[1]) if len(r) > 1 else ''] for i, p, t, *r in nodes])


def calltree(label, s, name, only=None, result=None, limit=40, side=False, skip_root=True):
    """Recursion so far: the active path plus the already explored branches beside it.
    name(call) -> text; only='dfs' keeps one function; result(call) -> text shown when finished."""
    calls = [c for c in s._calls if (not only or c.name == only) and not (skip_root and c.id == 0)]
    keep = {c.id for c in calls}
    by = {c.id: c for c in s._calls}
    def up(c):
        p = c.parent
        while p is not None and p not in keep: p = by[p].parent
        return p
    path, c = set(), s._call
    while c is not None: path.add(c.id); c = by.get(c.parent)
    shown = calls
    if len(calls) > limit:
        shown = [c for c in calls if c.id in path or up(c) in path or up(c) is None]
        if len(shown) > limit: shown = [c for c in shown if c.id in path or c in shown[-limit:]]
    ids = {c.id for c in shown}
    cur = s._call.id if s._call else None
    out = []
    for c in shown:
        p = up(c)
        while p is not None and p not in ids: p = up(by[p])
        text = fmt(name(c)); tok = 'active' if c.id == cur else 'info' if c.id in path else 'dim'
        if result and c.done:
            r = result(c)
            if isinstance(r, tuple): r, tok = r
            if r is not None and r != '': text += ' → ' + fmt(r) if text else fmt(r)
        out.append((c.id, p, text, tok))
    return nary(label, out, side=side)


def trie(label, root, end='#', path=None, children=None, side=False):
    """Prefix tree from nested dicts (or children(node) -> {char: node}).
    path is the word prefix to highlight."""
    out, count = [], [0]
    kids = children or (lambda n: {k: v for k, v in n.items() if k != end and isinstance(v, dict)})
    ended = (lambda n: isinstance(n, dict) and bool(n.get(end) if end in n else n.get('end') or n.get('is_word') or n.get('word')))
    def walk(n, parent, ch, on, depth):
        i = count[0]; count[0] += 1
        out.append((i, parent, ch, 'active' if on and depth == len(path or '') and depth else 'info' if on and depth else 'good' if ended(n) else 'plain'))
        for c, k in kids(n).items(): walk(k, i, c, on and depth < len(path or '') and (path or '')[depth] == c, depth + 1)
    if root is not None: walk(root, None, '•', bool(path), 0)
    return nary(label, out, side=side)


def heap(label, values, show=None, mark=None, side=False):
    """Binary heap drawn as a tree; index 0 is the root. show(value) -> text."""
    return nary(label, [(i, None if i == 0 else (i - 1) // 2, fmt(show(v) if show else v), (mark or {}).get(i, 'active' if i == 0 else 'plain')) for i, v in enumerate(values or [])], side=side)


def layout(nodes, edges, kind='circle', source=None):
    """Normalised positions. kind: 'circle' | 'layers' (left to right) | 'row'."""
    nodes = list(nodes); n = len(nodes)
    if kind == 'row' or n == 1: return {v: ((i + .5) / n, .5) for i, v in enumerate(nodes)}
    if kind == 'layers':
        lvl = {v: 0 for v in nodes}
        if source is not None:
            lvl = {}; q = deque([source]); lvl[source] = 0
            while q:
                u = q.popleft()
                for a, b, *_ in edges:
                    for x, y in ((a, b), (b, a)):
                        if x == u and y not in lvl: lvl[y] = lvl[u] + 1; q.append(y)
            m = max(lvl.values())
            for v in nodes: lvl.setdefault(v, m)
        else:
            for _ in nodes:
                for a, b, *_r in edges:
                    if a in lvl and b in lvl and lvl[b] < lvl[a] + 1 <= n: lvl[b] = lvl[a] + 1
        cols = defaultdict(list)
        for v in nodes: cols[lvl[v]].append(v)
        ks = sorted(cols)
        return {v: ((i + .5) / len(ks), (j + .5) / len(cols[k]) + (.04 if i % 2 and len(cols[k]) == 1 and len(ks) > 2 else 0)) for i, k in enumerate(ks) for j, v in enumerate(cols[k])}
    return {v: (.5 + .5 * math.cos(2 * math.pi * i / n - math.pi / 2), .5 + .5 * math.sin(2 * math.pi * i / n - math.pi / 2)) for i, v in enumerate(nodes)}


def graph(label, nodes, edges, directed=False, mark=None, edge_mark=None, ptr=None, sub=None, pos='circle', source=None, names=None, height=None, side=False):
    """Vertices and edges. edges=[(u, v, weight?)]; edge_mark={(u, v): token};
    sub={node: text beneath}; pos is a layout() kind or {node: (x, y)} in 0..1."""
    nodes = list(nodes); P = pos if isinstance(pos, dict) else layout(nodes, edges, pos, source)
    ix = {v: i for i, v in enumerate(nodes)}
    em = {}
    for (u, v), t in (edge_mark or {}).items():
        assert t in TOKENS
        em[u, v] = t
        if not directed: em[v, u] = t
    return _panel('graph', label, side, v=[fmt((names or {}).get(v, v)) for v in nodes], xy=[[round(P[v][0], 3), round(P[v][1], 3)] for v in nodes], h=height,
                  e=[[ix[u], ix[v], fmt(w[0]) if w and w[0] is not None else '', em.get((u, v), 'plain')] for u, v, *w in edges], dir=1 if directed else None,
                  mark={str(ix[k]): t for k, t in _marks(mark).items() if k in ix},
                  ptr=[[n, ix[t], k] for n, t, k in _ptrs(ptr) if t in ix],
                  sub={str(ix[k]): fmt(v) for k, v in (sub or {}).items() if k in ix and v is not None})


def mapping(label, d, mark=None, side=True, arrow='→', key=fmt, value=fmt):
    """Hash map as key → value entries, in insertion order."""
    m = _marks(mark, lambda k: key(k))
    return _panel('map', label, side, v=[[key(k), value(x)] for k, x in (d or {}).items()], mark=m, arrow=arrow)


def chips(label, values, mark=None, side=False, empty='empty'):
    """Loose collection: a set, result list, chosen path. mark by position."""
    vals = sorted(values, key=lambda x: (str(type(x)), x) if not isinstance(x, Node) else ('n', x.id)) if isinstance(values, (set, frozenset)) else list(values or [])
    return _panel('chips', label, side, v=[fmt(x) for x in vals], mark=_marks(mark, str), empty=empty)


def stack(label, values, mark=None, show=None, side=True):
    """Last item is the top. show(value) -> text."""
    return _panel('stack', label, side, v=[fmt(show(x) if show else x) for x in values or []], mark=_marks(mark, str))


def queue(label, values, mark=None, show=None, side=False):
    """First item is the front."""
    return _panel('queue', label, side, v=[fmt(show(x) if show else x) for x in values or []], mark=_marks(mark, str))


def intervals(label, rows, marker=None, side=False):
    """Number line. rows=[(row_label, [(start, end, token, text?)])], marker=(x, text)."""
    return _panel('intervals', label, side, rows=[[n, [[a, b, t[0] if t else 'plain', fmt(t[1]) if len(t) > 1 else ''] for a, b, *t in items]] for n, items in rows],
                  at=list(marker) if marker and marker[0] is not None else None)


def numline(label, lo, hi, ptr=None, window=None, mark=None, side=False):
    """Candidate answers lo..hi. window=(l, r) still possible; mark={value: token} tested."""
    return _panel('numline', label, side, lo=lo, hi=hi, ptr=_ptrs(ptr), win=list(window) if window and None not in window and window[0] <= window[1] else None, mark=_marks(mark, str))


def plane(label, points, mark=None, lines=None, names=None, side=False):
    """Points on a grid. lines=[(i, j, token, text?)] joins points by index."""
    return _panel('plane', label, side, v=[list(p) for p in points], names=[fmt(n) for n in names] if names else None, mark=_marks(mark, str),
                  lines=[[a, b, t[0] if t else 'info', fmt(t[1]) if len(t) > 1 else ''] for a, b, *t in lines or []])


def bits(label, rows, width=8, mark=None, side=False):
    """Binary rows. rows=[(name, integer)], mark={(row, bit_from_right): token}."""
    out = [[n, None if v is None else format(v & ((1 << width) - 1), f'0{width}b'), '' if v is None else fmt(v)] for n, v in rows]
    return _panel('bits', label, side, v=out, w=width, mark=_marks(mark, lambda k: f'{k[0]},{k[1]}'))


def ops(label, items, current=None, results=None, side=False):
    """Calls made to a designed data structure; current is an index."""
    return _panel('ops', label, side, v=[fmt(x) for x in items], cur=current, res=[None if r is None else fmt(r) for r in results] if results is not None else None)


def table(label, head, rows, mark=None, side=False):
    """Plain small table. mark={row_index: token}."""
    return _panel('table', label, side, head=[fmt(h) for h in head], v=[[fmt(x) for x in r] for r in rows], mark=_marks(mark, str))


# ---------------------------------------------------------------- execution
def _norm(line): return ''.join(line.split(' # ', 1)[0].split())


def _inline_test(line):
    """Condition of a one-line ``if x: action``, when evaluating it has no side effects."""
    if not line.startswith(('if ', 'elif ')) or line.endswith(':'): return None
    try: node = ast.parse(line.replace('elif ', 'if ', 1)).body[0].test
    except SyntaxError: return None
    safe = {'len', 'min', 'max', 'abs', 'sum', 'all', 'any', 'get', 'isdigit', 'isalnum', 'isalpha', 'lower', 'upper', 'startswith', 'endswith', 'count', 'issubset'}
    for c in ast.walk(node):
        if isinstance(c, ast.NamedExpr): return None
        if isinstance(c, ast.Call) and (getattr(c.func, 'id', None) or getattr(c.func, 'attr', None)) not in safe: return None
    return ast.unparse(node)


class SceneError(Exception): pass


def prepare(id, args):
    args = copy.deepcopy(args)
    for cls in _NODE_TYPES: cls.registry.clear()
    if id in st.LINK_IDS: return st.prepare(id, args)
    if id in st.TREE_IDS or id in st.TREE_RETURN_IDS: return st.prepare_tree(id, args)
    if id == 133: return st.prepare_graph(args)
    return args


def trace(id, code, args, sc):
    """Run the solution once and snapshot only the authored moments."""
    lines = code.splitlines(); norm = [_norm(l) for l in lines]
    indent = [len(l) - len(l.lstrip()) for l in lines]
    source = ast.parse(code, 'lesson.py')
    loop_bodies = defaultdict(list)
    inline_bodies = {}
    loop_headers = {}
    for node in ast.walk(source):
        if isinstance(node, (ast.For, ast.While)):
            loop_headers[node.lineno] = node
            if node.body[0].lineno == node.lineno:
                inline_bodies[node.lineno] = node.body[0].col_offset
                continue
            for line in range(node.body[0].lineno, node.body[-1].end_lineno + 1):
                loop_bodies[line].append(node.lineno)
    rules = {}
    for r in sc['steps']:
        at = _norm(r['at']); hits = [i + 1 for i, n in enumerate(norm) if n.startswith(at)]
        if not hits: raise SceneError(f'no statement starts with {r["at"]!r}')
        for h in hits: rules.setdefault(h, []).append(r)
    start_lines = set()
    if sc['start']:
        at = _norm(sc['start']); start_lines = {i + 1 for i, n in enumerate(norm) if n.startswith(at)}
        if not start_lines: raise SceneError(f'start: no statement starts with {sc["start"]!r}')
    ns = {'ListNode': st.ListNode, 'Node': st.GraphNode if id == 133 else st.Node, 'TreeNode': st.TreeNode}
    exec(compile(source, 'lesson.py', 'exec'), ns)
    fn = next(v for k, v in ns.items() if callable(v) and k not in ('ListNode', 'Node', 'TreeNode'))
    inputs = prepare(id, args)
    events, calls, info, pending, tests = [], [], {}, {}, {}
    passes, active, last = [], {}, {}
    inline_entries, inline_offsets = {}, {}
    boot = {'init': None, 'start': None, 'end': None}

    def enter(frame, header):
        loop = loop_headers[header]
        binding = loop.target if isinstance(loop, ast.For) else loop.test
        names = {node.id for node in ast.walk(binding) if isinstance(node, ast.Name)}
        values = {k: v for k, v in frame.f_locals.items() if k in names and (
            type(v) in (int, str) or isinstance(v, tuple) and len(v) <= 12 and all(type(x) in (int, str) for x in v))}
        active[frame, header] = len(passes)
        passes.append((header, values))

    # Lines on which each name bound only by a for loop is meaningful, per function.
    spans = {}
    for owner in ast.walk(source):
        if not isinstance(owner, ast.FunctionDef): continue
        mine, todo = [], list(owner.body)
        while todo:
            node = todo.pop(); mine.append(node)
            if not isinstance(node, (ast.FunctionDef, ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)): todo += ast.iter_child_nodes(node)
        params = {a.arg for a in owner.args.args}; within, other = {}, set(params)
        for node in mine:
            if isinstance(node, ast.For):
                for x in ast.walk(node.target):
                    if isinstance(x, ast.Name): within.setdefault(x.id, []).append((node.lineno, node.end_lineno))
        targets = {x for node in mine if isinstance(node, ast.For) for x in ast.walk(node.target)}
        other |= {x.id for x in mine if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store) and x not in targets}
        spans[owner.name] = {k: v for k, v in within.items() if k not in other}
        # A name written and read only inside one loop means nothing once that loop has ended.
        uses = {}
        for x in ast.walk(owner):
            if isinstance(x, ast.Name): uses.setdefault(x.id, []).append(x)
            elif isinstance(x, (ast.Nonlocal, ast.Global)): params |= set(x.names)
        blocks = sorted(((n.lineno, n.end_lineno) for n in mine if isinstance(n, (ast.For, ast.While))), key=lambda b: b[1] - b[0])
        for k, found in uses.items():
            if k in params or k in spans[owner.name] or not any(isinstance(x.ctx, ast.Store) for x in found): continue
            home = next((b for b in blocks if all(b[0] <= x.lineno <= b[1] for x in found)), None)
            if home: spans[owner.name][k] = [home]

    def stale(chainf, line):
        """Names left over from a finished loop or an outer call, which would mislead as current values."""
        out = set()
        for f in reversed(chainf):
            here = line if f is chainf[0] and line else f.f_lineno
            for k in (*f.f_code.co_varnames, *f.f_code.co_cellvars): (out.discard if k in f.f_locals else out.add)(k)
            for k, loops in spans.get(f.f_code.co_name, {}).items():
                if not any(a <= here <= b for a, b in loops): out.add(k)
        return out

    def shot(frame, _at=None, **meta):
        w = _world(); chainf, f = [], frame
        while f is not None and f.f_code.co_filename == 'lesson.py': chainf.append(f); f = f.f_back
        v = {}
        for f in reversed(chainf):
            for k, x in f.f_locals.items():
                y = _snap(x, w)
                if y is not _SKIP: v[k] = y
        cs = [copy.copy(c) for c in calls]
        cid = info[frame]
        return State(v, _args=args, _calls=cs, _call=cs[cid], _nodes=w, _stale=stale(chainf, _at), **meta)

    def record(frame, line, rule, snapshot, entered=None):
        # Use the matched statement's line, even when the tracer has already
        # reached the next statement. A helper also inherits its caller's pass.
        drawn = set()
        if entered is not None:
            drawn.add(active[frame, entered])
        while frame is not None and frame.f_code.co_filename == 'lesson.py':
            for header in loop_bodies.get(line, ()):
                if (frame, header) in active:
                    drawn.add(active[frame, header])
            frame = frame.f_back
            if frame is not None:
                line = frame.f_lineno
                header = inline_offsets.get(frame.f_code, {}).get(frame.f_lasti)
                if (frame, header) in active:
                    drawn.add(active[frame, header])
        events.append((rule, snapshot, len(passes), drawn))

    def settle(frame, lineno, ret=None):
        """The pending statement of this frame has completed."""
        p = pending.get(frame)
        if not p: return
        line, rs, begin = p
        head = norm[line - 1]
        entered = line if lineno is not None and line in loop_bodies.get(lineno, ()) else None
        if line in inline_bodies and active.get((frame, line), -1) >= begin:
            entered = line
        if lineno == line and line not in loop_headers and ' for ' in lines[line - 1]: return   # comprehension iteration
        del pending[frame]
        branch = None
        if line in inline_bodies:
            if entered is None: return
        elif line in loop_headers:
            branch = entered is not None
            if isinstance(loop_headers[line], ast.For) and not branch: return
        elif head.endswith(':'):
            branch = lineno is not None and lineno > line and all(indent[k] > indent[line - 1] for k in range(line, lineno) if norm[k])
        elif frame in tests: branch = tests.pop(frame)
        sn = shot(frame, line, _branch=branch, _ret=ret)
        for r in rs:
            if not r['before']: record(frame, line, r, sn, entered)

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != 'lesson.py' or frame.f_code.co_name.startswith('<'): return None
        if event == 'call':
            par = frame.f_back
            while par is not None and par not in info: par = par.f_back
            w = _world()
            info[frame] = len(calls)
            calls.append(Call(len(calls), info.get(par), frame.f_code.co_name, {k: _none(_snap(v, w)) for k, v in frame.f_locals.items()}))
            if inline_bodies and frame.f_code not in inline_entries:
                # A one-line suite shares its source line with the condition.
                # The first instruction in its body runs only on a real pass.
                first, offsets = {}, {}
                for op in dis.get_instructions(frame.f_code):
                    line, col = op.positions.lineno, op.positions.col_offset
                    if line in inline_bodies and col is not None and col >= inline_bodies[line]:
                        first.setdefault(line, op.offset)
                        offsets[op.offset] = line
                inline_entries[frame.f_code] = {offset: line for line, offset in first.items()}
                inline_offsets[frame.f_code] = offsets
            return tracer
        if event == 'opcode':
            header = inline_entries[frame.f_code].get(frame.f_lasti)
            if header is not None: enter(frame, header)
        elif event == 'line':
            if inline_entries.get(frame.f_code): frame.f_trace_opcodes = True
            h = last.get(frame); last[frame] = frame.f_lineno
            if h in loop_bodies.get(frame.f_lineno, ()):
                enter(frame, h)
            settle(frame, frame.f_lineno)
            if boot['init'] is None: boot['init'] = shot(frame)
            if boot['start'] is None and frame.f_lineno in start_lines: boot['start'] = shot(frame)
            rs = rules.get(frame.f_lineno)
            if rs and frame not in pending:
                if any(r['before'] for r in rs):
                    sn = shot(frame)
                    for r in rs:
                        if r['before']: record(frame, frame.f_lineno, r, sn)
                pending[frame] = (frame.f_lineno, rs, len(passes))
                t = _inline_test(lines[frame.f_lineno - 1].strip())
                if t:
                    try: tests[frame] = bool(eval(t, {**frame.f_globals, **frame.f_locals}))
                    except Exception: pass
            if len(events) > 6000: raise SceneError('more than 6000 matching moments; use a smaller example')
        elif event == 'return':
            w = _world(); ret = _none(_snap(arg, w))
            settle(frame, None, ret)
            c = calls[info[frame]]; c.done, c.ret = True, ret
            if info[frame] == 0: boot['end'] = shot(frame, _ret=ret)
        return tracer

    random.seed(0); old = sys.gettrace(); sys.settrace(tracer)
    try: fn(**inputs)
    finally: sys.settrace(old)
    if boot['end'] is None: raise SceneError('solution did not finish')
    boot['passes'] = passes
    boot['loop_headers'] = loop_headers
    return boot, events


def _spoken(text, names):
    """Use the variable names in sentences too, for scenes written with short pointer names such as L and R."""
    short = [l for l in names if l != 'a' and l.isalpha() and (len(l) == 1 or l in ('curr', 'prev'))]
    if not text or not short: return text
    edge = r'(?<![\w"′’\'])(' + '|'.join(short) + r')(?![\w"′’\'])'
    text = re.sub(edge + r' (right|left)\b', lambda m: names[m[1]] + (' forward' if m[2] == 'right' else ' back'), text)
    return re.sub(edge, lambda m: names[m[1]], text)

def _named(panel, names):
    """Label arrows with the variable they stand for. A value written after the name is kept: "L 4" -> "left 4"."""
    def name(text):
        head, _, tail = text.rpartition(' ') if text.rsplit(' ', 1)[-1].lstrip('-').isdigit() else (text, '', '')
        return names.get(head, head) + (' ' + tail if tail else '')
    for key in ('ptr', 'nptr'):
        if panel.get(key): panel[key] = [[name(str(p[0])), *p[1:]] for p in panel[key]]
    return panel


def _card_arrows(view, s, wanted, hidden):
    """Add an arrow for each listed variable that is in use, at the place its value names."""
    for name, at, shift in ((w, 0, 0) if isinstance(w, str) else (*w, 0)[:3] for w in wanted):
        v = s._vars.get(name)
        if v is None or name in s._stale or name in hidden: continue
        panel = view[at]
        if panel['t'] == 'tree': place = v.id if any(n['id'] == v.id for n in panel['nodes']) else None
        else:
            v = v + shift if shift else v
            if panel['t'] == 'graph': place = panel['v'].index(fmt(v)) if fmt(v) in panel['v'] else None
            else: place = v if 0 <= v < len(panel['v']) else None
        if place is None: continue
        tone = panel.get('mark', {}).get(str(place), panel.get('mark', {}).get(place, 'active'))
        panel.setdefault('ptr', []).append([name, place, 'active' if tone in ('dim', 'plain') else tone])


def _settle_panels(out):
    """Keep one scale per bar chart and time line, and point out the map entry a step changed."""
    same = defaultdict(list)
    for i, fr in enumerate(out):
        for p in fr['view']: same[p['t'], p['label'], p['side']].append((i, p))
    for (kind, *_), found in same.items():
        panels = [p for _, p in found]
        if kind == 'bars':
            tops = [max([1, *p['v'], *[w[0] for w in p.get('water', {}).values()], *p.get('level', [0])[:1], *([p['box'][2]] if p.get('box') else [])]) for p in panels]
            for p, top in zip(panels, tops):
                if top < max(tops): p['hi'] = max(tops)
        elif kind == 'intervals':
            ends = [[x for _, items in p['rows'] for a, b, *_ in items for x in (a, b)] for p in panels]
            every = [x for e in ends for x in e]
            for p, e in zip(panels, ends):
                if e and (min(e), max(e)) != (min(every), max(every)): p['range'] = [min(every), max(every)]
        elif kind == 'map':
            for (_, old), (i, p) in zip(found, found[1:]):
                new = [k for k, v in p['v'] if [k, v] not in old['v']]
                if 0 < len(new) <= 2 and not p.get('mark') and i < len(out) - 1: p['mark'] = {k: 'active' for k in new}


def frames(id, kind, code, args, result, audit=None):
    """Build the serialisable frames for one approach."""
    sc = SCENES[id, kind]; boot, events = trace(id, code, args, sc)
    init = boot['init'] or boot['end']
    call = lambda f, s: f(s) if callable(f) else f
    out, prev = [], None

    def emit(s, title, say, calc, plan, tone):
        nonlocal prev
        s.__dict__.update(_init=init, _prev=prev, _n=len(out))
        view = [_named(p, POINTER_NAMES.get((id, kind), {})) for p in sc['view'](s) if p]
        fr = {'title': call(title, s), 'say': call(say, s) or '', 'view': view}
        c = call(calc, s); t = call(tone, s); pl = call(plan, s)
        if c: fr['calc'] = fmt(c)
        if t: fr['tone'] = t
        if pl is not None:
            if not 0 <= pl < len(sc['plan']): raise SceneError(f'plan index {pl} out of range')
            fr['plan'] = pl
        if sc['facts']:
            fr['facts'] = [[f[0], fmt(f[1]), f[2] if len(f) > 2 else 'plain'] for f in sc['facts'](s) if f and f[1] is not None]
        if s._phase == 'end': fr['facts'] = [['Answer', fmt(s._result) if s._result != '' else '"" (empty)', 'good']] + [f for f in fr.get('facts', []) if f[1] != fmt(s._result)]
        if s._phase == 'step':
            fr['live'] = live_variables(s)
            _card_arrows(view, s, ARROWS.get((id, kind), ()), {f[0] for f in fr.get('facts', []) if f[1] == 'hidden'})
        out.append(fr); prev = s

    passes, lines, seen = boot['passes'], code.splitlines(), 0
    calm = tuple(_norm(k) for k in sc['routine'])
    for k in calm:
        if not any(_norm(lines[h - 1]).startswith(k) for h in boot['loop_headers']):
            raise SceneError(f'routine: no loop starts with {k!r}')

    def missed(stop, drawn):
        """Return the passes between frames that this frame does not depict."""
        return [(lines[h - 1].strip(), v) for i, (h, v) in enumerate(passes[seen:stop], seen)
                if i not in drawn and not _norm(lines[h - 1]).startswith(calm)]

    def note(s, gone):
        if not gone: return
        text = sc['gap'](s.clone(_gap=gone, _init=init, _prev=out_prev())) if sc['gap'] else ''
        if text: out[-1]['gap'] = text
        if audit is not None: audit.append((len(out) - 1, gone, text or ''))

    before = [None]
    def out_prev(): return before[0]
    first = (boot['start'] or init).clone(_phase='start')
    emit(first, 'Start', sc['intro'], None, None, None)
    for r, s, stop, drawn in events:
        for sub in (r['expand'](s.clone(_init=init, _prev=prev)) if r['expand'] else [None]):
            t = s.clone(_sub=sub, _init=init, _prev=prev)
            if r['where'] and not r['where'](t): continue
            before[0] = prev; emit(t, r['title'], r['say'], r['calc'], r['plan'], r['tone'])
            note(t, missed(stop, drawn)); seen = stop
    end = boot['end'].clone(_phase='end', _result=result); before[0] = prev
    emit(end, 'Done', sc['outro'], None, None, 'good'); note(end, missed(len(passes), ()))
    if sc['condense']:
        head, tail, *description = sc['condense']
        if len(out) > head + tail + 1:
            omitted = out[head:-tail]
            out = out[:head] + out[-tail:]
            if description:
                text = description[0](omitted)
                out[head]['gap'] = ' '.join(filter(None, (text, out[head].get('gap'))))
            else:
                out[head]['skipped'] = len(omitted)
    _settle_panels(out)
    names = POINTER_NAMES.get((id, kind), {})
    for fr in out:
        for key in ('title', 'say', 'calc', 'gap'):
            if key in fr: fr[key] = _spoken(fr[key], names)
    return {'plan': [_spoken(item, names) for item in sc['plan']], 'frames': out}


# ---------------------------------------------------------------- authoring checks
import re
_CODE = re.compile(r'==|\+=|-=|!=|<=|>=|\bdef\b|\blen\(|\brange\(|\bself\.|\w\[\w+\]|\b[a-z]+_[a-z_]+\b|\bappend\(|\bheapq\b|//|\*\*')


def lint(id, kind, data):
    """Problems a reviewer should look at. 'E' must be fixed, 'W' needs judgement."""
    out = []; fs = data['frames']; n = len(fs)
    sig = [(p['t'], p['label'], p['side']) for p in fs[0]['view']]
    if not 2 <= len(data['plan']) <= 5: out.append(('E', f'plan has {len(data["plan"])} items, want 2-5'))
    for i, f in enumerate(fs):
        for key in ('title', 'say', 'calc', 'gap'):
            if re.search(r'\blog n\b|n²|\bquadratic|\blinear time|\bO\(', str(f.get(key) or '')): out.append(('E', f'frame {i} states complexity; that belongs below, with the code'))
    for t in data['plan']:
        if len(t) > 64: out.append(('E', f'plan item too long: {t!r}'))
    for i, f in enumerate(fs):
        if [(p['t'], p['label'], p['side']) for p in f['view']] != sig:
            out.append(('E', f'frame {i}: panels change ({[p["label"] for p in f["view"]]}); always return the same panels, empty if needed'))
        if not f['view']: out.append(('E', f'frame {i}: nothing drawn'))
        if len(f['view']) > 4: out.append(('W', f'frame {i}: {len(f["view"])} panels is a lot'))
        if len(f.get('gap', '')) > 150: out.append(('E', f'frame {i}: note about undrawn passes too long ({len(f["gap"])})'))
        for k in ('title', 'say', 'calc', 'gap'):
            t = f.get(k) or ''
            if _CODE.search(re.sub(r'"[^"]*"', '', t)): out.append(('E', f'frame {i} {k} looks like code: {t!r}'))
        if len(f['title']) > 60: out.append(('E', f'frame {i}: title too long: {f["title"]!r}'))
        if len(f['say']) > 230: out.append(('E', f'frame {i}: explanation too long ({len(f["say"])})'))
        if not f['say']: out.append(('E', f'frame {i}: no explanation'))
        if 'None' in f['say'] and 'None' not in repr(f['view']) and 'None' in f['title']: out.append(('W', f'frame {i}: text mentions None'))
        if i and f['view'] == fs[i - 1]['view'] and f.get('facts') == fs[i - 1].get('facts') and f.get('live') == fs[i - 1].get('live'):
            out.append(('E' if i < n - 1 else 'W', f'frame {i} ({f["title"]}): nothing visible changed'))
        if 0 < i < n - 1 and f.get('plan') is None: out.append(('E', f'frame {i}: no plan index'))
        if sum(card[1] != 'hidden' for card in f.get('facts', [])) > 5: out.append(('E', f'frame {i}: more than 5 facts'))
    for a, b in zip(fs[1:], fs[2:]):
        if a['say'] == b['say'] and a['title'] == b['title'] and a.get('calc') == b.get('calc'):
            out.append(('W', f'repeated narration: {a["title"]!r} / {a["say"][:50]!r}')); break
    says = [f['say'] for f in fs]
    top = max(set(says), key=says.count)
    if says.count(top) > 4: out.append(('W', f'the same sentence appears in {says.count(top)} of {n} frames, make it about the values: {top[:60]!r}'))
    if n < 6: out.append(('W', f'only {n} frames; is the example rich enough?'))
    if n > 50: out.append(('E', f'{n} frames; use a smaller example, a where filter or condense'))
    if 'good' in [t for p in fs[0]['view'] for t in (p.get('mark') or {}).values()]: out.append(('E', 'opening frame already highlights a result'))
    return out
