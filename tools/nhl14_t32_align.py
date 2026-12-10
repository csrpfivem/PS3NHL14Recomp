"""[NHL 14] Align an NHL 15 function with its NHL 14 twin and print the aligned text around NHL 15 addresses.

    python -I tools/nhl14_t32_align.py <N15 func start> <N14 func start> <N15 addr> ... [-c ctx]
    python -I tools/nhl14_t32_align.py <N15 func start> <N14 func start> all

Function ends come from each program's lifted function table.
"""
import difflib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(WORK, 'ps3recomp', 'ps3recomp-master', 'tools'))
from ppu_disasm import disassemble_bytes   # noqa: E402
sys.path.insert(0, HERE)
import nhl15_t32_map as M   # noqa: E402

W15 = os.path.normpath(os.path.join(WORK, '..', '..', 'NHL 15 PS3', 'port'))


def ins(img, s):
    e = img.func_of(s)[1]
    va, off, _ = img.segs[0]
    return disassemble_bytes(img.d[off + s - va: off + e - va], s, True)


def main():
    args = sys.argv[1:]
    ctx = 6
    if '-c' in args:
        k = args.index('-c'); ctx = int(args[k + 1]); del args[k:k + 2]
    S = M.Img(os.path.join(W15, 'bin', 'EBOOT_v101.elf'), os.path.join(W15, 'nhl', 'port', 'recompiled', 'ppu_recomp_table.cpp'))
    N = M.Img(os.path.join(WORK, 'bin', 'EBOOT_v101.elf'), os.path.join(WORK, 'nhl', 'port', 'recompiled', 'ppu_recomp_table.cpp'))
    ss, ns = int(args[0], 16), int(args[1], 16)
    A, B = ins(S, ss), ins(N, ns)
    sm = difflib.SequenceMatcher(None, [M.norm(i.raw) for i in A], [M.norm(i.raw) for i in B], autojunk=False)
    rows = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
            rows += [(i1 + k, j1 + k) for k in range(i2 - i1)]
        else:
            rows += [(i, None) for i in range(i1, i2)] + [(None, j) for j in range(j1, j2)]
    print('ratio %.3f  (%d vs %d insns)' % (sm.ratio(), len(A), len(B)))
    fmt = lambda i: '%08X %08X %-7s %-24s' % (i.addr, i.raw, i.mnemonic, i.operands[:24])
    if args[2:] == ['all']:
        sel = [rows]
        want = set()
    else:
        want = {int(x, 16) for x in args[2:]}
        sel = []
        for w in sorted(want):
            k = next(n for n, r in enumerate(rows) if r[0] is not None and A[r[0]].addr == w)
            sel.append(rows[max(0, k - ctx): k + ctx + 1])
    for part in sel:
        print('----')
        for r in part:
            a = fmt(A[r[0]]) if r[0] is not None else ''
            b = fmt(B[r[1]]) if r[1] is not None else ''
            mark = '>' if r[0] is not None and A[r[0]].addr in want else ' '
            print('%s%-58s | %s' % (mark, a, b))


if __name__ == '__main__':
    main()
