import os
import sys

# Futoshiki solver, revised after benchmarking (see README):
# bitmask domains + queue-driven propagation -- singleton eviction
# from row/column, inequality bounds carried through empty cells
# (a < b trims a below max(b) and b above min(a)) -- plus hidden
# singles in rows/columns, rechecked only for units a shrink
# touched (dirty-unit bitmask). Branching: fewest candidates first,
# values ascending. This beat full-sweep propagation ~14x and the
# plain queue version ~3x on the practice file.

_STRUCT = {}


def _struct(n):
    got = _STRUCT.get(n)
    if got is None:
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        peers = []
        for r in range(n):
            for c in range(n):
                p = [r * n + cc for cc in range(n) if cc != c]
                p += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(p))
        cell_units = [(i // n, n + i % n) for i in range(n * n)]
        got = (units, peers, cell_units)
        _STRUCT[n] = got
    return got


def solve_one(n, givens, ineqs):
    nn = n * n
    full = (1 << n) - 1
    dom = [full] * nn
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)
    units, peers, cell_units = _struct(n)
    # less[i]: cells that must exceed i; greater[i]: cells below i.
    less = [[] for _ in range(nn)]
    greater = [[] for _ in range(nn)]
    for a, b in ineqs:  # a < b
        less[a].append(b)
        greater[b].append(a)

    def propagate(dom, queue, dirty):
        inq = bytearray(nn)
        for i in queue:
            inq[i] = 1
        while True:
            head = 0
            while head < len(queue):
                i = queue[head]
                head += 1
                inq[i] = 0
                d = dom[i]
                if d == 0:
                    return False
                u1, u2 = cell_units[i]
                dirty |= (1 << u1) | (1 << u2)
                if d & (d - 1) == 0:  # singleton: evict from row/column
                    keep = ~d
                    for p in peers[i]:
                        pd = dom[p]
                        if pd & d:
                            nd = pd & keep
                            if nd == 0:
                                return False
                            dom[p] = nd
                            if not inq[p]:
                                inq[p] = 1
                                queue.append(p)
                li = less[i]
                if li:  # i < b  =>  b > min(i)
                    keep = ~((1 << ((d & -d).bit_length())) - 1)
                    for b in li:
                        bd = dom[b]
                        nd = bd & keep
                        if nd != bd:
                            if nd == 0:
                                return False
                            dom[b] = nd
                            if not inq[b]:
                                inq[b] = 1
                                queue.append(b)
                gi = greater[i]
                if gi:  # a < i  =>  a < max(i)
                    keep = (1 << (d.bit_length() - 1)) - 1
                    for a in gi:
                        ad = dom[a]
                        nd = ad & keep
                        if nd != ad:
                            if nd == 0:
                                return False
                            dom[a] = nd
                            if not inq[a]:
                                inq[a] = 1
                                queue.append(a)
            if not dirty:
                return True
            # Hidden singles in touched units: a value occurring in
            # exactly one cell of a row/column (and not already
            # placed there) forces that cell. Bitwise once/twice.
            queue = []
            check = dirty
            dirty = 0
            while check:
                bit_u = check & -check
                check ^= bit_u
                unit = units[bit_u.bit_length() - 1]
                once = 0
                twice = 0
                placed = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                    if d & (d - 1) == 0:
                        placed |= d
                if once != full:  # a value has nowhere to go
                    return False
                hid = once & ~twice & ~placed
                while hid:
                    bit = hid & -hid
                    hid ^= bit
                    for i in unit:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                dom[i] = bit
                                if not inq[i]:
                                    inq[i] = 1
                                    queue.append(i)
                            break
            if not queue:
                return True

    def search(dom):
        # MRV: first cell with fewest candidates (>1)
        best = -1
        best_cnt = n + 1
        for i, d in enumerate(dom):
            cnt = d.bit_count()
            if cnt == 0:
                return None
            if 1 < cnt < best_cnt:
                best_cnt = cnt
                best = i
                if cnt == 2:
                    break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            if propagate(nd, [best], 0):
                got = search(nd)
                if got is not None:
                    return got
        return None

    if not propagate(dom, list(range(nn)), (1 << (2 * n)) - 1):
        return None
    sol = search(dom)
    return [d.bit_length() for d in sol]


def solve_batch(data):
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, givens, ineqs)
        for r in range(n):
            out_lines.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = []
    if os.path.isdir(in_dir):
        names = [x for x in os.listdir(in_dir) if x.endswith(".in")]
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve_batch(data)
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, name[:-3] + ".out")
        with open(out_path, "w") as f:
            f.write(result)
        os.chmod(out_path, 0o644)
    else:
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.write(solve_batch(data))


if __name__ == "__main__":
    main()
