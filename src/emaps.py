#!/usr/bin/env python3
"""Enumerate fixed-point-free maps e:[n]->[n] up to conjugation (isomorphism of functional digraphs).

Structure: a functional digraph is a multiset of components; a component is a directed cycle (length >= 2,
since no fixed points) of rooted trees (root on the cycle, edges point towards the root).  Canonical forms:
rooted tree = sorted tuple of child canonical forms; component = lexicographically least rotation of the
cycle's tree sequence (rotations only: direction matters); digraph = sorted tuple of components.
Cross-checked by brute force (canonical form under all n! relabellings) for n <= 6.
"""
import itertools, functools, sys


@functools.lru_cache(None)
def trees(k):
    """All rooted unlabeled trees with k nodes, canonical."""
    if k == 1:
        return [()]
    out = set()
    # children forests with k-1 nodes: multisets of trees
    for forest in forests(k - 1):
        out.add(forest)
    return sorted(out)


@functools.lru_cache(None)
def forests(k, maxt=None):
    """Multisets (sorted tuples, non-increasing) of rooted trees with total k nodes."""
    if k == 0:
        return [()]
    res = []
    for s in range(1, k + 1):
        for t in trees(s):
            if maxt is not None and (s, t) > maxt:
                continue
            for rest in forests(k - s, (s, t)):
                res.append(tuple(sorted((t,) + rest, reverse=True)))
    return sorted(set(res))


def size(t):
    return 1 + sum(size(c) for c in t)


def components(k):
    """Canonical components with k nodes: cycles of length L>=2 of rooted trees."""
    out = set()
    for L in range(2, k + 1):
        def rec(rem, slots, acc):
            if slots == 0:
                if rem == 0:
                    yield tuple(acc)
                return
            for s in range(1, rem - slots + 2):
                for t in trees(s):
                    yield from rec(rem - s, slots - 1, acc + [t])
        for seq in rec(k, L, []):
            rots = [seq[i:] + seq[:i] for i in range(L)]
            out.add(min(rots))
    return sorted(out)


def digraphs(n):
    comps = {k: components(k) for k in range(2, n + 1)}
    allc = [(k, c) for k in comps for c in comps[k]]
    res = []
    def rec(rem, start, acc):
        if rem == 0:
            res.append(tuple(acc)); return
        for i in range(start, len(allc)):
            k, c = allc[i]
            if k <= rem:
                rec(rem - k, i, acc + [c])
    rec(n, 0, [])
    return res


def realise(dg):
    """Concrete map e (list) for a canonical digraph."""
    e = {}
    nxt = [0]
    def new():
        v = nxt[0]; nxt[0] += 1; return v
    def tree(t, parent_target):
        r = new(); e[r] = parent_target
        for c in t:
            tree(c, r)
        return r
    for comp in dg:
        roots = [new() for _ in comp]
        for i, r in enumerate(roots):
            e[r] = roots[(i + 1) % len(roots)]
        for r, t in zip(roots, comp):
            for c in t:
                tree(c, r)
    return [e[v] for v in range(len(e))]


def canon_brute(e):
    n = len(e)
    best = None
    for p in itertools.permutations(range(n)):
        q = [0] * n
        for i, pi in enumerate(p):
            q[pi] = i
        f = tuple(p[e[q[j]]] for j in range(n))
        if best is None or f < best:
            best = f
    return best


if __name__ == '__main__':
    for n in range(2, 7):
        dgs = digraphs(n)
        reps = {canon_brute(realise(d)) for d in dgs}
        brute = {canon_brute(tuple(f)) for f in itertools.product(range(n), repeat=n) if all(f[i] != i for i in range(n))}
        print(n, len(dgs), len(reps), len(brute), 'OK' if len(reps) == len(dgs) == len(brute) else 'MISMATCH')
    print(8, len(digraphs(8)))
