# Draft notes
# Futoshiki: Latin square (rows/cols are permutations of 1..N) plus
# inequality clues between cells; every puzzle has a unique solution.
# Plain backtracking is far too slow on hard 8x8s, and checking
# inequalities only against filled neighbours is not enough either:
# bounds must travel through still-empty cells.
# Keep each cell's candidates as a bitmask and propagate with a work
# queue: a singleton removes its value from row/column peers, and
# for a < b, a keeps only values below b's maximum while b keeps
# only values above a's minimum (full arc consistency for <).
# Then scan rows/columns for hidden singles with bit tricks (values
# occurring in exactly one cell), but only units a shrink touched.
# Branch on the cell minimising candidates/(1+activity), where a
# cell's activity grows when it takes part in a contradiction or a
# failed guess (a cheap weighted-degree heuristic); values ascend.
# Insurance: if search passes 2500 nodes, restart from root probing
# (try every candidate, drop those that contradict), keeping activity.
# I/O: only file in MAKEFUN_INPUT_DIR (else /input) -> same stem .out
# in MAKEFUN_OUTPUT_DIR (else /output); stdin/stdout if no input dir.
import os
import sys

sys.setrecursionlimit(10000)

_cache = {}


def geometry(n):
    """Peers (same row/col), units (rows then cols), unit ids per cell."""
    g = _cache.get(n)
    if g is None:
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + cc for cc in range(n) if cc != c]
                ps += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(ps))
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        row = tuple(i // n for i in range(n * n))
        col = tuple(n + i % n for i in range(n * n))
        g = (tuple(peers), tuple(units), row, col)
        _cache[n] = g
    return g


class _Budget(Exception):
    pass


def solve(n, givens, edges):
    """givens: list of n*n ints (0 = empty). edges: list of (a, b), a < b.

    Returns list of n*n values 1..n.
    """
    peers, units, row, col = geometry(n)
    nn = n * n
    full = (1 << n) - 1
    adj = [[] for _ in range(nn)]
    for a, b in edges:
        adj[a].append((a, b))
        adj[b].append((a, b))
    adj = [tuple(x) for x in adj]
    activity = [0.0] * nn
    nodes = [0]
    budget = [2500]

    def propagate(dom, stack):
        """Shrink domains to a fixed point; False on contradiction.

        stack lists cells whose domain just shrank (all cells at root).
        """
        inq = bytearray(nn)
        dirty = bytearray(2 * n)
        if len(stack) > 1:
            dirty = bytearray(b"\x01" * (2 * n))
        for x in stack:
            inq[x] = 1
            dirty[row[x]] = 1
            dirty[col[x]] = 1
        while True:
            while stack:
                x = stack.pop()
                inq[x] = 0
                dx = dom[x]
                if dx == 0:
                    activity[x] += 1
                    return False
                if dx & (dx - 1) == 0:  # singleton: clear peers
                    ndx = ~dx
                    for p in peers[x]:
                        if dom[p] & dx:
                            dom[p] &= ndx
                            if dom[p] == 0:
                                activity[p] += 1
                                activity[x] += 1
                                return False
                            dirty[row[p]] = 1
                            dirty[col[p]] = 1
                            if not inq[p]:
                                inq[p] = 1
                                stack.append(p)
                for a, b in adj[x]:
                    da = dom[a]
                    db = dom[b]
                    na = da & ((1 << (db.bit_length() - 1)) - 1)
                    if na != da:
                        if na == 0:
                            activity[a] += 1
                            return False
                        dom[a] = na
                        da = na
                        dirty[row[a]] = 1
                        dirty[col[a]] = 1
                        if not inq[a]:
                            inq[a] = 1
                            stack.append(a)
                    nb = db & ~((1 << (da & -da).bit_length()) - 1)
                    if nb != db:
                        if nb == 0:
                            activity[b] += 1
                            return False
                        dom[b] = nb
                        dirty[row[b]] = 1
                        dirty[col[b]] = 1
                        if not inq[b]:
                            inq[b] = 1
                            stack.append(b)
            # Hidden singles, only in units touched by a shrink.
            progressed = False
            for ui in range(2 * n):
                if not dirty[ui]:
                    continue
                dirty[ui] = 0
                unit = units[ui]
                once = 0
                twice = 0
                for cell in unit:
                    d = dom[cell]
                    twice |= once & d
                    once |= d
                if once != full:
                    return False  # some value has no home in this unit
                unique = once & ~twice
                while unique:
                    bit = unique & -unique
                    unique ^= bit
                    for cell in unit:
                        if dom[cell] & bit:
                            if dom[cell] != bit:
                                dom[cell] = bit
                                progressed = True
                                dirty[row[cell]] = 1
                                dirty[col[cell]] = 1
                                if not inq[cell]:
                                    inq[cell] = 1
                                    stack.append(cell)
                            break
            if not progressed:
                return True

    def search(dom, stack):
        nodes[0] += 1
        if nodes[0] > budget[0]:
            raise _Budget
        if not propagate(dom, stack):
            return None
        best = -1
        best_key = None
        for cell in range(nn):
            d = dom[cell]
            if d & (d - 1):
                key = d.bit_count() / (1.0 + activity[cell])
                if best_key is None or key < best_key:
                    best_key = key
                    best = cell
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            child = dom[:]
            child[best] = bit
            got = search(child, [best])
            if got is not None:
                return got
            activity[best] += 0.3
        return None

    def probe(dom):
        """Drop every candidate whose trial propagation contradicts."""
        propagate(dom, list(range(nn)))
        changed = True
        while changed:
            changed = False
            for cell in range(nn):
                d = dom[cell]
                if d & (d - 1) == 0:
                    continue
                while d:
                    bit = d & -d
                    d ^= bit
                    if not dom[cell] & bit:
                        continue
                    trial = dom[:]
                    trial[cell] = bit
                    if not propagate(trial, [cell]):
                        dom[cell] &= ~bit
                        changed = True
                        propagate(dom, [cell])
        return dom

    dom0 = [full if v == 0 else 1 << (v - 1) for v in givens]
    try:
        solved = search(dom0[:], list(range(nn)))
    except _Budget:
        budget[0] = 1 << 62
        solved = search(probe(dom0), [])
    return [d.bit_length() for d in solved]


def run(data):
    nums = list(map(int, data.split()))
    pos = 1
    out_lines = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        edges = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            edges.append((r1 * n + c1, r2 * n + c2))
        grid = solve(n, givens, edges)
        for r in range(n):
            out_lines.append(" ".join(map(str, grid[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = []
    if os.path.isdir(in_dir):
        names = sorted(f for f in os.listdir(in_dir)
                       if os.path.isfile(os.path.join(in_dir, f)))
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        stem = name[:-3] if name.endswith(".in") else name
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, stem + ".out"), "w") as fh:
            fh.write(run(data))
    else:
        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
