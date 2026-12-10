"""[NHL 14 #333-#339] Makes tools/nhl14_league_hooks.py from tools/nhl15_league_hooks.py: each NHL 15 hook's
function -> its NHL 14 twin (tools/nhl14_map.py), the NHL 15 lifted body (its unhooked lift, nhl/t32/baseline or
patched of the NHL 15 port) aligned line by line with NHL 14's (the port tree, or nhl_t32_funcs.cpp for a
32-team copy), each edit moved to its NHL 14 line, and the edit's addresses (labels, return addresses, called
functions, the group table offset) rewritten to NHL 14's.

    python -I tools/nhl14_league_hooks_gen.py [--report]

Problems (no twin, an edit line with no NHL 14 partner, a token with no NHL 14 value) are listed and nothing
is written."""
import difflib
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..'))
W15 = os.path.normpath(os.path.join(WORK, '..', '..', 'NHL 15 PS3', 'port'))
sys.path.insert(0, HERE)
import nhl14_map            # noqa: E402
import nhl15_league_hooks as H15   # noqa: E402

HEAD = re.compile(r'^void (func_[0-9A-F]{8}(?:_t32)?)\(ppu_context\* ctx\) \{')
# twins the mapper cannot place by itself (found by hand: tools/nhl14_t32_patch.py's notes)
FUNC_HINT = {0x0028937C: 0x00273C40}   # the season start (helper inlined three times in NHL 14)
# edits placed by pattern (the only such line in the NHL 14 function): the season start's league read
HAND_FIND = {'func_0028937C': r'^ctx->gpr\[4\] = vm_read32\(ctx->gpr\[\d+\] \+ 0x2AC\);$'}
TOK = re.compile(r'loc_[0-9A-F]{8}|func_[0-9A-F]{8}|0x00[0-9A-F]{6}|0x0F[0-9A-F]{6}|-?\d+|0x[0-9A-F]+')


def load_funcs(paths):
    out = {}
    for p in paths:
        lines = open(p, encoding='latin-1').read().replace('\r\n', '\n').split('\n')
        cur = None
        for ln in lines:
            m = HEAD.match(ln)
            if m:
                cur = m.group(1)
                out[cur] = [ln]
                continue
            if cur is None:
                continue
            out[cur].append(ln)
            if ln == '}':
                cur = None
    return out


def norm(ln):
    ln = ln.strip()
    ln = re.sub(r'loc_[0-9A-F]{8}', 'L', ln)
    ln = re.sub(r'func_[0-9A-F]{8}', 'F', ln)
    ln = re.sub(r'0x0[0-9A-F]{7}', 'A', ln)
    return ln


def norm2(ln):   # looser: every number
    return re.sub(r'-?0x[0-9A-F]+|-?\d+', 'N', norm(ln))


def align(a, b):
    """{index in a: index in b} for lines that pair up."""
    pair = {}
    na, nb = [norm(x) for x in a], [norm(x) for x in b]
    sm = difflib.SequenceMatcher(None, na, nb, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                pair[i1 + k] = j1 + k
        elif tag == 'replace':
            # loosely equal lines (numbers differ) in a block of the same length
            sub = difflib.SequenceMatcher(None, [norm2(x) for x in a[i1:i2]], [norm2(x) for x in b[j1:j2]], autojunk=False)
            for t2, x1, x2, y1, y2 in sub.get_opcodes():
                if t2 == 'equal':
                    for k in range(x2 - x1):
                        pair[i1 + x1 + k] = j1 + y1 + k
    return pair


def tokens(ln):
    return TOK.findall(ln)


def main():
    report = '--report' in sys.argv
    m = nhl14_map.Map()
    r15 = os.path.join(W15, 'nhl', 't32')
    base15 = load_funcs(sorted(glob.glob(os.path.join(r15, 'baseline', 'recompiled', 'ppu_recomp_[0-9]*.cpp'))))
    pat15 = load_funcs(sorted(glob.glob(os.path.join(r15, 'patched', 'recompiled', 'ppu_recomp_[0-9]*.cpp'))))
    t32_15 = set(re.findall(r'^void (func_[0-9A-F]{8})_t32\(', open(os.path.join(W15, 'nhl', 'port', 'nhl_t32_funcs.cpp'), encoding='latin-1').read(), re.M))
    rec14 = os.path.join(WORK, 'nhl', 'port', 'recompiled')
    where14 = {}
    cur14 = {}
    for p in sorted(glob.glob(os.path.join(rec14, 'ppu_recomp_[0-9]*.cpp'))):
        f = load_funcs([p])
        cur14.update(f)
        for k in f:
            where14[k] = os.path.basename(p)
    t32_14 = load_funcs([os.path.join(WORK, 'nhl', 'port', 'nhl_t32_funcs.cpp')])
    gtab14 = None
    bad, out = [], []
    for h in H15.HOOKS:
        f15 = h['func']
        a15 = int(f15[5:], 16)
        nf, how, det = (FUNC_HINT[a15], 'hint', '') if a15 in FUNC_HINT else m.func(a15)
        if nf is None:
            bad.append('%s: no NHL 14 twin (%s)' % (f15, det))
            continue
        f14 = 'func_%08X' % nf
        if h['t32']:
            src = list(pat15[f15])
            key14 = f14 + '_t32'
            if key14 not in t32_14:
                bad.append('%s -> %s: no 32-team copy in NHL 14 (the patch does not change it there?)' % (f15, f14))
                continue
            dst = t32_14[key14]
        else:
            src = list(base15[f15])
            if f15 in t32_15:
                src.insert(1, '    if (nhl_t32_on) { %s_t32(ctx); return; }   /* [NHL-T32] 32 teams (Puck Peak) */' % f15)
            if f14 not in cur14:
                bad.append('%s -> %s: not in the NHL 14 tree' % (f15, f14))
                continue
            dst = cur14[f14]
        pair = align(src, dst)
        # token map from paired lines with the same token count
        tmap = {f15: f14, '0x%08X' % (a15 + 4): '0x%08X' % (nf + 4)}
        for i, j in pair.items():
            ta, tb = tokens(src[i]), tokens(dst[j])
            if len(ta) == len(tb):
                for x, y in zip(ta, tb):
                    if x != y and (x.startswith(('loc_', 'func_', '0x00', '0x0F')) or x == '-20792'):
                        tmap.setdefault(x, y)
        # labels: the label line itself
        for i, ln in enumerate(src):
            mm = re.match(r'^(loc_[0-9A-F]{8}):$', ln)
            if mm and i in pair:
                lm = re.match(r'^(loc_[0-9A-F]{8}):$', dst[pair[i]])
                if lm:
                    tmap[mm.group(1)] = lm.group(1)

        def sub(text, what):
            def rep(mo):
                t = mo.group(0)
                if t.startswith('func_') and t not in tmap:
                    r = m.func(int(t[5:], 16))
                    if r[0] is None:
                        bad.append('%s %s: no NHL 14 function for %s' % (f15, what, t))
                        return t
                    tmap[t] = 'func_%08X' % r[0]
                if t in tmap:
                    return tmap[t]
                if t.startswith(('loc_', '0x00', '0x0F')) and len(t) >= 10:
                    bad.append('%s %s: no NHL 14 value for %s' % (f15, what, t))
                return t
            return re.sub(r'loc_[0-9A-F]{8}|func_[0-9A-F]{8}|0x0[0F][0-9A-F]{6}|-20792', rep, text)

        ops = []
        for i, old, new in h['ops']:
            # NHL 15's index: the old lines there (or within 2), else trust it
            i15 = i
            if old:
                hits = [k for k in range(max(0, i - 2), i + 3) if [x.strip() for x in src[k:k + len(old)]] == old]
                if not hits:
                    bad.append('%s @%d: old lines not in the NHL 15 lift: %r' % (f15, i, old[0][:70]))
                    continue
                i15 = hits[0]
            found = [k for k, x in enumerate(dst) if old and f15 in HAND_FIND and re.match(HAND_FIND[f15], x.strip())]
            if found:
                if len(found) != 1:
                    bad.append('%s: HAND_FIND matches %d lines' % (f15, len(found)))
                    continue
                j = found[0]
            elif i15 not in pair:
                # an insertion before an unpaired line: try the next paired line
                k = i15
                while k < len(src) and k not in pair:
                    k += 1
                if old or k >= len(src) or k - i15 > 1:
                    bad.append('%s @%d: no NHL 14 partner for %r' % (f15, i15, src[i15].strip()[:80]))
                    continue
                j = pair[k]
            else:
                j = pair[i15]
            old14 = [x.strip() for x in dst[j:j + len(old)]] if old else []
            if old and [norm2(x) for x in old14] != [norm2(x) for x in old]:
                bad.append('%s @%d: NHL 14 line differs: %r vs %r' % (f15, i15, old14, old))
                continue
            if old:   # tokens of the old lines -> NHL 14's
                for x, y in zip(sum((tokens(o) for o in old), []), sum((tokens(o) for o in old14), [])):
                    if x != y:
                        tmap.setdefault(x, y)
            new14 = [sub(x, '@%d' % i15).replace('NHL15-', 'NHL14-') for x in new]
            if old:   # registers NHL 14 holds the same values in (gpr[21] -> gpr[20] ...): only when the old line has them once each
                ra = re.findall(r'gpr\[\d+\]', ' '.join(old))
                rb = re.findall(r'gpr\[\d+\]', ' '.join(old14))
                rmap = {x: y for x, y in zip(ra, rb) if x != y}
                if rmap and len(set(ra)) == len(ra):
                    new14 = [re.sub(r'gpr\[\d+\]', lambda mo: rmap.get(mo.group(0), mo.group(0)), x) for x in new14]
                    if report:
                        print('  registers %s' % rmap)
            # the group table offset: NHL 14's own immediate in its old line
            if old and '-20792' in old[0]:
                imm = re.search(r'\(int64_t\)\((-?0x[0-9A-F]+|-?\d+)\)', old14[0]).group(1)
                gtab14 = imm if gtab14 is None else gtab14
                new14 = [x.replace('-20792', imm) for x in new14]
            ops.append((j, old14, new14))
            if report:
                print('%s -> %s%s: NHL 15 @%d -> NHL 14 @%d %s' % (f15, f14, ' (t32)' if h['t32'] else '', i15, j, '(replace)' if old else '(insert)'))
        decls = [sub(d, 'decl').replace('NHL15-', 'NHL14-') for d in h['decls']]
        e = {'func': f14, 't32': h['t32'], 'decls': decls, 'ops': ops,
             'file': '../nhl_t32_funcs.cpp' if h['t32'] else where14[f14]}
        if 'wrap' in h:
            e['wrap'] = [sub(x, 'wrap').replace(f15, f14).replace('NHL15-', 'NHL14-') for x in h['wrap']]
        out.append(e)
    # NHL 15's hand hook outside nhl15_league_hooks.py: the ice ads (NHL 15 func_0021E084, ppu_recomp_019; NHL 14's
    # twin has the same body, league in r6)
    nf = m.func(0x0021E084)[0]
    out.append({'func': 'func_%08X' % nf, 't32': False,
                'decls': ['extern "C" void nhl_ice_ads_league(ppu_context* ctx);   /* [NHL14-333c] nhl_hle.cpp */'],
                'ops': [(1, [], ['nhl_ice_ads_league(ctx);   /* [NHL14-333c] added leagues (r6 >= 22) take a stock league\'s ice ads */'])],
                'file': where14['func_%08X' % nf]})
    if bad:
        print('\n'.join(bad))
        sys.exit('%d problem(s), nothing written' % len(bad))
    src = open(os.path.join(HERE, 'nhl15_league_hooks.py'), encoding='utf-8').read()
    head, rest = src.split('HOOKS =', 1)
    body = rest[rest.index('\n\n\ndef main'):]
    import pprint
    head = ('"""[NHL 14 #333-#339] Team packs: tools/nhl15_league_hooks.py carried to NHL 14 by tools/nhl14_league_hooks_gen.py\n'
            '(generated: run that again rather than editing this). NHL 14 group table offset: %s.\n\n'
            '    python -I tools/nhl14_league_hooks.py [--check]\n"""\n' % gtab14) + head[head.index('import os'):]
    head = head.replace(r"rb'\[NHL15-33[3-9]\]'", r"rb'\[NHL14-33[3-9]\]'")
    text = head + 'HOOKS = ' + pprint.pformat(out, width=160, sort_dicts=False) + body
    open(os.path.join(HERE, 'nhl14_league_hooks.py'), 'w', encoding='utf-8', newline='\n').write(text)
    print('wrote tools/nhl14_league_hooks.py: %d functions, %d edits, group table offset %s' % (len(out), sum(len(e['ops']) for e in out), gtab14))


if __name__ == '__main__':
    main()
