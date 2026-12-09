import os
from bisect import bisect_right
from itertools import islice

CAP = 2000000


def dp_cap(items, W):
    dp = [0] * (W + 1)
    for wi, vi in items:
        dp[wi:] = [a if a >= b else b
                   for a, b in zip(dp[wi:],
                                   map(vi.__add__, dp[:W + 1 - wi]))]
    return dp[W]


def dp_val(items, W, tot_v):
    INF = 1 << 62
    dp = [INF] * (tot_v + 1)
    dp[0] = 0
    for wi, vi in items:
        dp[vi:] = [a if a <= b else b
                   for a, b in zip(dp[vi:],
                                   map(wi.__add__, dp[:tot_v + 1 - vi]))]
    ok = list(map(W.__ge__, dp))
    return len(ok) - 1 - ok[::-1].index(True)


def mitm(items, W):
    h = len(items) // 2
    A, B = items[:h], items[h:]

    def subs(part):
        res = [(0, 0)]
        for wi, vi in part:
            res += [(w + wi, v + vi) for w, v in res if w + wi <= W]
        return res

    b = subs(B)
    b.sort()
    bw = []
    bv = []
    best = -1
    for w, v in b:
        if v > best:
            best = v
            bw.append(w)
            bv.append(v)
    ans = 0
    for w, v in subs(A):
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            t = v + bv[i]
            if t > ans:
                ans = t
    return ans


def frontier(items, W):
    fr = [(0, 0)]
    for wi, vi in items:
        new = [(w + wi, v + vi) for w, v in fr if w + wi <= W]
        merged = sorted(fr + new)
        pruned = []
        best = -1
        cur_w = None
        cur_v = None
        for w, v in merged:
            if w != cur_w:
                if cur_w is not None and cur_v > best:
                    best = cur_v
                    pruned.append((cur_w, cur_v))
                cur_w, cur_v = w, v
            else:
                cur_v = v
        if cur_w is not None and cur_v > best:
            pruned.append((cur_w, cur_v))
        fr = pruned
    return fr[-1][1]


def solve_case(items, W, tot_w, tot_v):
    n = len(items)
    if n == 0:
        return 0
    if tot_w <= W:
        return tot_v
    cc = n * W
    vc = n * tot_v
    if cc <= CAP and cc <= vc:
        return dp_cap(items, W)
    if vc <= CAP:
        return dp_val(items, W, tot_v)
    if n <= 30:
        return mitm(items, W)
    return frontier(items, W)


def main():
    inp = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    for name in os.listdir(inp):
        if not name.endswith('.in'):
            continue
        nums = list(map(int, open(os.path.join(inp, name), 'rb').read().split()))
        p = 0
        t = nums[p]
        p += 1
        res = []
        for _ in range(t):
            n = nums[p]
            W = nums[p + 1]
            p += 2
            items = []
            tot_w = 0
            tot_v = 0
            for _ in range(n):
                w = nums[p]
                v = nums[p + 1]
                p += 2
                if w <= W and v > 0:
                    items.append((w, v))
                    tot_w += w
                    tot_v += v
            res.append(str(solve_case(items, W, tot_w, tot_v)))
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, name[:-3] + '.out'), 'w') as f:
            f.write('\n'.join(res))
            f.write('\n')


main()
