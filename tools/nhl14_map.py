"""[NHL 14] Map NHL 15 1.01 code addresses to NHL 14 1.01 (BLUS31179).

    import nhl14_map; m = nhl14_map.Map(); m.func(nhl15_func_start) / m.addr(nhl15_addr, word)

nhl15_t32_map.Mapper picks a twin by instruction pattern alone; when NHL 14 has the same body more
than once (small getters, copies) it took the candidate nearest by address, which means nothing
across games (a patched function's callers often pointed elsewhere). Here:
  1. anchors: functions whose normalised body is unique in both programs;
  2. only the anchors that keep their order (longest increasing run by NHL 14 address);
  3. any other function is looked for between the NHL 14 places of its neighbouring anchors
     (exact body first, then the closest by difflib), and
  4. its callers vote (every NHL 15 `bl` to it, mapped into NHL 14).
Map.func returns (nhl14 start, how, detail); how is 'anchor', 'between', 'vote' or None.
"""
import bisect
import difflib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nhl15_t32_map as M   # noqa: E402

W14 = os.path.normpath(os.path.join(HERE, '..'))
W15 = os.path.normpath(os.path.join(W14, '..', '..', 'NHL 15 PS3', 'port'))


def _sigs(img):
    out = {}
    for i, s in enumerate(img.funcs):
        e = img.funcs[i + 1] if i + 1 < len(img.funcs) else s + 4
        if e - s > 0x20000:
            continue
        out[s] = tuple(M.norm(w) for w in img.words(s, e))
    return out


def _lis(pairs):
    """Longest run of pairs (sorted by first) with increasing second."""
    tails, idx, prev = [], [], [-1] * len(pairs)
    for i, (_a, b) in enumerate(pairs):
        k = bisect.bisect_left(tails, b)
        if k == len(tails):
            tails.append(b); idx.append(i)
        else:
            tails[k] = b; idx[k] = i
        prev[i] = idx[k - 1] if k else -1
    out, i = [], idx[-1] if idx else -1
    while i >= 0:
        out.append(pairs[i]); i = prev[i]
    return out[::-1]


def _bl_index(img):
    va, off, sz = img.segs[0]
    ws = struct.unpack('>%dI' % (sz // 4), img.d[off: off + sz // 4 * 4])
    out = {}
    for i, w in enumerate(ws):
        if w >> 26 == 18 and (w & 3) == 1:
            li = w & 0x03FFFFFC
            out.setdefault(va + 4 * i + (li - 0x04000000 if li & 0x02000000 else li), []).append(va + 4 * i)
    return out


def bl_target(img, a):
    w = img.word(a)
    if w is None or w >> 26 != 18 or (w & 3) != 1:
        return None
    li = w & 0x03FFFFFC
    return a + (li - 0x04000000 if li & 0x02000000 else li)


class Map:
    def __init__(self):
        self.S = M.Img(os.path.join(W15, 'bin', 'EBOOT_v101.elf'), os.path.join(W15, 'nhl', 'port', 'recompiled', 'ppu_recomp_table.cpp'))
        self.N = M.Img(os.path.join(W14, 'bin', 'EBOOT_v101.elf'), os.path.join(W14, 'nhl', 'port', 'recompiled', 'ppu_recomp_table.cpp'))
        self.ss, self.ns = _sigs(self.S), _sigs(self.N)
        cs, cn = {}, {}
        for s, g in self.ss.items():
            cs.setdefault(g, []).append(s)
        for s, g in self.ns.items():
            cn.setdefault(g, []).append(s)
        self.by_sig = cn
        pairs = sorted((v[0], cn[g][0]) for g, v in cs.items() if len(v) == 1 and len(cn.get(g, ())) == 1 and len(g) >= 8)
        self.anchors = _lis(pairs)
        self.a_src = [a for a, _b in self.anchors]
        self.amap = dict(self.anchors)
        self.nfuncs = self.N.funcs
        self._bl = None
        self.cache = {}

    def between(self, fs):
        k = bisect.bisect_left(self.a_src, fs)
        lo = self.anchors[k - 1][1] if k else 0
        hi = self.anchors[k][1] if k < len(self.anchors) else 1 << 32
        return lo, hi

    def _vote(self, fs, depth):
        if self._bl is None:
            self._bl = _bl_index(self.S)
        v = {}
        for c in self._bl.get(fs, [])[:150]:
            cs = self.S.func_of(c)[0]
            nc = self._uniq().get(cs)
            if nc is None and depth == 0:
                nc = self.func(cs, 1)[0]
            if nc is None:
                continue
            na = self.place(cs, c, nc)
            t = bl_target(self.N, na) if na is not None else None
            if t is not None:
                v[t] = v.get(t, 0) + 1
        if not v:
            return None, 0, 0
        b = max(v, key=v.get)
        return b, v[b], sum(v.values())

    def _uniq(self):
        if not hasattr(self, '_u'):
            cs = {}
            for s, g in self.ss.items():
                cs.setdefault(g, []).append(s)
            self._u = {v[0]: self.by_sig[g][0] for g, v in cs.items()
                       if len(v) == 1 and len(self.by_sig.get(g, ())) == 1 and len(g) >= 4}
            self._sidx = {s: i for i, s in enumerate(self.S.funcs)}
            self._nidx = {s: i for i, s in enumerate(self.N.funcs)}
        return self._u

    def neighbours(self, fs, cand, reach=8):
        """How many of fs's neighbours (by index, +-reach) have their unique twin at the same offset from cand."""
        u = self._uniq()
        i, j = self._sidx.get(fs), self._nidx.get(cand)
        if i is None or j is None:
            return 0
        n = 0
        for d in range(-reach, reach + 1):
            if d and 0 <= i + d < len(self.S.funcs) and 0 <= j + d < len(self.N.funcs):
                t = u.get(self.S.funcs[i + d])
                if t is not None and t == self.N.funcs[j + d]:
                    n += 1
        return n

    def candidates(self, fs, keep=6):
        sig = self.ss.get(fs)
        if sig is None:
            return []
        exact = self.by_sig.get(sig, [])
        if exact:
            return [(s, 1.0) for s in exact]
        out = []
        for s, g in self.ns.items():
            if abs(len(g) - len(sig)) > max(3, len(sig) // 10):
                continue
            m = difflib.SequenceMatcher(None, g, sig, autojunk=False)
            lim = out[-1][1] if len(out) >= keep else 0.5
            if m.real_quick_ratio() < lim or m.quick_ratio() < lim:
                continue
            r = m.ratio()
            if r >= lim:
                out.append((s, r))
                out.sort(key=lambda x: -x[1])
                del out[keep:]
        return out

    def func(self, fs, depth=0):
        cache = self.cache if depth == 0 else self.__dict__.setdefault('cache1', {})
        if fs in cache:
            return cache[fs]
        cache[fs] = (None, None, 'cycle')
        u = self._uniq()
        if fs in u:
            r = (u[fs], 'anchor', '')
            cache[fs] = r
            return r
        cands = self.candidates(fs) if depth == 0 else [(s, 1.0) for s in self.by_sig.get(self.ss.get(fs), [])]
        scored = sorted(((self.neighbours(fs, s), q, s) for s, q in cands), reverse=True)
        cv, n, tot = self._vote(fs, depth) if depth == 0 else (None, 0, 0)
        best = scored[0] if scored else None
        second = scored[1][0] if len(scored) > 1 else -1
        det = 'cands %d, best %s nb=%d q=%.3f (next nb %d), vote %s %d/%d' % (
            len(cands), '%08X' % best[2] if best else '-', best[0] if best else 0, best[1] if best else 0, second,
            '%08X' % cv if cv else '-', n, tot)
        if cv is not None and n >= 10 and n * 10 >= tot * 9:
            r = (cv, 'vote', det)   # many callers agree: stronger than a few neighbours
        elif best and best[0] >= 3 and best[0] > second and (cv is None or cv == best[2]):
            r = (best[2], 'neighbours', det)
        elif cv is not None and n >= 2 and n * 10 >= tot * 7 and (not best or cv == best[2] or best[0] <= second):
            r = (cv, 'vote', det)
        elif best and len(cands) == 1 and best[1] >= 0.95 and (cv is None or cv == best[2]):
            r = (best[2], 'only', det)
        elif best and best[0] >= 2 and best[0] > second and cv == best[2]:
            r = (best[2], 'neighbours+vote', det)
        else:
            r = (None, None, det)
        cache[fs] = r
        return r

    def place(self, fs, a, ns):
        """The NHL 14 address of NHL 15 instruction a (in function fs) inside NHL 14 function ns."""
        sig, nsig = self.ss.get(fs), self.ns.get(ns)
        if sig is None or nsig is None:
            return None
        k = (a - fs) // 4
        if sig == nsig:
            return ns + 4 * k
        sm = difflib.SequenceMatcher(None, sig, nsig, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if i1 <= k < i2 and tag in ('equal', 'replace') and (i2 - i1) == (j2 - j1):
                return ns + 4 * (j1 + k - i1)
        return None

    def addr(self, a, word=None):
        """(nhl14 addr or None, status, nhl14 func, how)"""
        fs = self.S.func_of(a)[0]
        ns, how, det = self.func(fs)
        if ns is None:
            return None, 'NO FUNC (%s)' % det, None, how
        na = self.place(fs, a, ns)
        if na is None:
            return None, 'NOT ALIGNED', ns, how
        w = self.N.word(na)
        if word is not None and w != word:
            return na, 'WORD %08X' % (w or 0), ns, how
        return na, 'OK', ns, how
