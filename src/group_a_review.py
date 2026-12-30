"""Presentation metadata for the reported Group A lessons."""
from importlib import import_module


AUXILIARY_SPACE = {
    1: ('O(1)', 'O(n) map'),
    242: ('O(n + m) sorted copies', 'O(1) letter counts'),
    49: ('O(k) temporary sort', 'O(n) count keys'),
    15: ('O(r) deduplication set', 'O(n) sorted copy'),
    424: ('O(1) letter counts', 'O(1) letter counts'),
    48: ('O(n²) matrix copy', 'O(1)'),
    380: ('O(n) values', 'O(n) list and index map'),
    76: ('O(n + u) slices and counts', 'O(u) letter counts'),
    138: ('O(n) reference lists', 'O(n) clone map'),
    146: ('O(capacity) order and map', 'O(capacity) nodes and map'),
    75: ('O(1) three counts', 'O(1) three pointers'),
    33: ('O(1)', 'O(1) search indices'),
    22: ('O(n) candidate', 'O(n²) path prefixes'),
    78: ('O(n) current subset', 'O(n) stack and path'),
    215: ('O(n) sorted copy', 'O(k) heap'),
    23: ('O(N) collected values', 'O(k) heap'),
    25: ('O(n) node references', 'O(1) node references'),
    4: ('O(m + n) merged array', 'O(1) cut positions'),
    103: ('O(h) recursion stack', 'O(w) queue and level deque'),
    199: ('O(w) queue and level buffer', 'O(h) recursion stack'),
    200: ('O(L) land and component', 'O(R × C) visited set and stack'),
    207: ('O(V + E) sets', 'O(V + E) graph and queue'),
    787: ('O(V + E + k) graph and stack', 'O(V) distance arrays'),
    79: ('O(L²) path prefixes', 'O(L) stack and visited cells'),
    124: ('O(h) recursion stack', 'O(h) recursion stack'),
}

RESULT_NOTES = {
    49: 'The order of the groups and the order of words within each group can vary.',
    78: 'Either approach may list the subsets in a different order. The collection of subsets is what matters.',
    380: 'Each getRandom can return any value currently stored, with every stored value equally likely. The example shows one possible run.',
}


# Groups where every lesson is reviewed: cards come from live variables and every breakdown is authored.
REVIEWED_GROUPS = {'a_b', 'b_b', 'c_b', 'a_c', 'b_c', 'a_d', 'b_d', 'a_e', 'b_e', 'c_c', 'c_d', 'c_e', 'd_a', 'd_b', 'd_c', 'd_d', 'd_e', 'a_a', 'b_a', 'c_a'}


def group_of(row):
    return f"{row['sheet'][0]}_{row['group'][-1]}".lower()


def breakdown_for(row, kind):
    group = group_of(row)
    if row['id'] not in AUXILIARY_SPACE and group not in REVIEWED_GROUPS:
        return None
    return import_module(f'breakdowns_{group}').BREAKDOWNS[row['id'], kind]
