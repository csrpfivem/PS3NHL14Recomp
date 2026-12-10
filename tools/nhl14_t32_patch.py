"""[NHL 14 #329] Puck Peak's 32-team patch, from its NHL 15 1.01 form (nhl/t32/t32_patch_nhl15.json,
played through on NHL 15) placed in NHL 14 1.01 (BLUS31179).

    python -I tools/nhl14_t32_patch.py [--report]

Writes nhl/t32/t32_patch_nhl14.json (the input of tools/nhl_t32_lift.py). Every NHL 15 write / cave
is placed by tools/nhl14_map.py (unique twins, neighbours, caller votes; the original word must be
NHL 14's) unless the tables below say otherwise; cave words that load a guest code address (lis r12 /
ori r12) get the NHL 14 function. The hand tables were made with tools/nhl14_t32_align.py:

  HAND_WRITES   NHL 15 address -> NHL 14 writes (an empty list drops it)
  HAND_CAVES    NHL 15 hook -> NHL 14 (hook, game word, words) (None drops it)
  NEW_WRITES / NEW_CAVES   NHL 14 only
  CAVE_WORDS    NHL 15 hook -> {index: NHL 14 word}

What differs from NHL 15, and why:
  - years: NHL 14's own season is 2013-14 (GetSeasonYear 2013 + months), NHL 15's 2014-15, so the
    year shifts are one more again (2026 = 2013 + 13): nhl_t32_extract.py --nhl14 rewrites them to
    nhl_t32_k + 2.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import nhl14_map   # noqa: E402

S_CODE_END, N_CODE_END = 0x1AB62B4, 0x1AE69C0

HAND_WRITES = {
    # team list sort: NHL 14 compares both team bytes against 30 in another order
    0x00128AAC: [(0x00303E50, 0x2C86001E, 0x2C860020)],
    0x00128AD0: [(0x00303E64, 0x2C05001E, 0x2C050020)],
    # NHL Pacific list: NHL 14 builds the same 7 teams in another order (22 -> Seattle 30)
    0x002318D8: [(0x001792C0, 0x38A00016, 0x38A0001E)],
    # farm keys: li r30,30 scheduled elsewhere
    0x0027F008: [(0x00269B14, 0x3BC0001E, 0x3BC00020)],
    # NHL 15's helper func_002835D4 (for each of 30 teams) is inlined three times in NHL 14's
    # func_00273C40 (the twin of NHL 15's func_0028937C, its only caller)
    0x00283644: [(0x0027429C, 0x2C1F001E, 0x2C1F0020), (0x00274300, 0x2C1F001E, 0x2C1F0020),
                 (0x00275178, 0x2C1E001E, 0x2C1E0020)],
    # next season's calendar (func_0026F660, frame 0x780 as NHL 15's): stack argument, team map
    0x00284BE0: [(0x0026F6A0, 0x812107F4, 0x81210874)],
    0x00284D14: [(0x0026F794, 0x30A100B0, 0x30A10780)],
    # NHL 15 func_0028937C -> NHL 14 func_00273C40 (helper inlined, registers differ)
    0x00289A54: [(0x00274540, 0x3BE0001E, 0x3BE00020),    # the count of 30 ...
                 (0x002745F8, 0x3B20001E, 0x3B200020)],   # ... NHL 14 loads it again for 0x88(r1) of func_00272750
    0x00289A74: [(0x0027455C, 0x3860232C, 0x38602584)],   # 30 x 300 + 4 bytes -> 32 x 300 + 4
    0x00289ABC: [(0x002745A4, 0x2C11001E, 0x2C110020)],
    0x00289ADC: [(0x002745CC, 0x38A0001E, 0x38A00020)],
    0x00289D70: [(0x002748D4, 0x38A0001E, 0x38A00020)],
    0x00289E00: [(0x00274968, 0x38A0001E, 0x38A00020)],
    # a dropped store: NHL 14 stores r26 there (NHL 15 r24)
    0x00286DAC: [(0x002717DC, 0x93430080, 0x60000000)],
    # game day: beq over the unused lookup (same +0x48 to the join in NHL 14)
    0x002978F0: [(0x00282474, 0x482090C5, 0x41820048)],
    # an 8-entry table -> 16 (NHL 14 func_00370E68, reorganised but the same allocation)
    0x0033B478: [(0x00370F30, 0x38800008, 0x38800010)],
    # team list screen loops (NHL 15 func_00F698E0 -> NHL 14 func_00E668C0, by its callers)
    0x00F69BA4: [(0x00E66B68, 0x2C03001E, 0x2C030020)],
    0x00F69C30: [(0x00E66BF4, 0x2C1E001E, 0x2C1E0020)],   # NHL 14 counts in r30 (NHL 15 r29)
    0x00F69C78: [(0x00E66C38, 0x2C0E001E, 0x2C0E0020)],   # NHL 14 keeps the index in r14
    # 60 -> 64 entries (NHL 15 func_00F6DE24 -> NHL 14 func_00E6B478, the same 0x8C loop)
    0x00F6E0E8: [(0x00E6B760, 0x2C03003C, 0x2C030040)],
    # 0x5704 -> 0x5884 bytes (NHL 15 func_00288EC8 -> NHL 14 func_00273724)
    0x00288FA8: [(0x00273804, 0x38605704, 0x38605884)],
}
NEW_WRITES = []
HAND_CAVES = {}
NEW_CAVES = []
CAVE_WORDS = {}
# caves whose last word replays the hooked instruction: NHL 14's own instruction there differs
REGAME = {0x002315D0, 0x0023161C, 0x002316C8}
# years: NHL 15 address -> (NHL 14 base word or None, new word). NHL 14's own season is 2013-14,
# one before NHL 15's, so every shift is one more (nhl_t32_extract.py --nhl14 rewrites them).
YEAR = {
    0x0040D2FC: (None, 0x38C3000D),   # GetCurrentSeasonYearRangeForLeague: + 13
    0x002E3F68: (0x306307DD, 0x306307EA),   # GetSeasonYear: 2013 + months -> 2026 + months
    0x001648BC: (None, 0x3B23000D),   # age of a birth year: + 13
    0x003730CC: (None, 0x3863FFF3),   # age as a fraction: - 13
    0x00403754: (None, 0x3AE3000D),   # GetSalaryCapYearStrings: + 13
    0x004080D4: (None, 0x3063000E),   # GetTeamMatchIDByDate: league year + 14
}
NO_REMAP = {0x004A7B88}   # the salary cap cave: its words are values (replaced by nhl_t32_cap)
# NHL 15 data address -> NHL 14 (data words, written at boot): the All-Star record's two team
# slots and the team room's {count 1291} words (NHL 14's room table at 0x01B014F8)
DATA = {0x01AFDAD8: 0x01B1C308, 0x01AFDADC: 0x01B1C30C,   # after "nhlng", {30, 31} in both
        0x01B1841C: 0x01B0158C, 0x01B18424: 0x01B01594}


def same_call(m, a, na):
    """NHL 15 `bl` at a and NHL 14 `bl` at na call twin functions."""
    if na is None:
        return False
    ts, tn = nhl14_map.bl_target(m.S, a), nhl14_map.bl_target(m.N, na)
    return ts is not None and tn is not None and m.func(ts)[0] == tn


# data addresses a cave builds (lis rX + addi / addic rY, rX): NHL 15 -> NHL 14. The team walk cave (NHL 15
# 0x00129D4C) reads the database handle table 0x01ACFD04 + 0x70; NHL 14's table is 0x01B043A0 (the same field
# offsets: func_0011EC48 / func_00128228 = NHL 14 func_002E7928 / func_003035B4 read +0x48 / +0x158 of it).
# Without this NHL 14 read NHL 15's address: an empty team walk, no pack teams in Play Now with 32 teams on.
CAVE_DATA = {0x01ACFD04: 0x01B043A0}


def remap_cave_data(ws, hook, bad):
    out, hi = list(ws), {}
    for k, w in enumerate(ws):
        op, rd, ra, imm = w >> 26, (w >> 21) & 31, (w >> 16) & 31, w & 0xFFFF
        if op == 15 and ra == 0:
            hi[rd] = k
            continue
        if op in (12, 13, 14) and ra in hi:
            a = ((ws[hi[ra]] & 0xFFFF) << 16) + (imm - 0x10000 if imm & 0x8000 else imm) & 0xFFFFFFFF
            if a >= S_CODE_END and a < 0x10000000 and a not in CAVE_DATA:
                bad.append('cave %08X: data address %08X has no NHL 14 place (CAVE_DATA)' % (hook, a))
            if a in CAVE_DATA:
                na = CAVE_DATA[a]
                lo = na & 0xFFFF
                hi16 = (na >> 16) + (1 if lo & 0x8000 else 0)
                out[hi[ra]] = (ws[hi[ra]] & 0xFFFF0000) | hi16
                out[k] = (w & 0xFFFF0000) | lo
                print('  cave %08X: data %08X -> %08X' % (hook, a, na))
        if op != 15 and rd in hi:
            hi.pop(rd, None)
    return out


def remap_cave(m, ws, hook, bad):
    ws = remap_cave_data(ws, hook, bad)
    out, hi = list(ws), None
    for k, w in enumerate(ws):
        op, rd, ra = w >> 26, (w >> 21) & 31, (w >> 16) & 31
        if op == 15 and rd == 12 and ra == 0:
            hi = k
        elif op == 24 and rd == 12 and ra == 12 and hi is not None:
            a = (ws[hi] & 0xFFFF) << 16 | (w & 0xFFFF)
            if a < S_CODE_END:
                fs = m.S.func_of(a)[0]
                nf, how, det = m.func(fs)
                if nf is None:
                    bad.append('cave %08X: no NHL 14 function for %08X (%s)' % (hook, a, det))
                    na = 0
                elif a == fs:
                    na = nf
                else:
                    na = m.place(fs, a, nf)
                    if na is None or m.N.word(na) != m.S.word(a):
                        bad.append('cave %08X: %08X not placed in %08X' % (hook, a, nf))
                        na = 0
                if how not in ('anchor',):
                    print('  cave %08X: %08X -> %08X (%s %s)' % (hook, a, na or 0, how, det))
                out[hi] = (ws[hi] & 0xFFFF0000) | (na >> 16)
                out[k] = (w & 0xFFFF0000) | (na & 0xFFFF)
            hi = None
    return out


def main():
    m = nhl14_map.Map()
    src = json.load(open(os.path.join(WORK, 'nhl', 't32', 't32_patch_nhl15.json')))
    writes, caves, bad = {}, {}, []

    def put(a, g, n, why):
        if a in writes and writes[a][1:] != (g, n):
            bad.append('%08X written twice (%s)' % (a, why))
        writes[a] = (a, g, n)

    for a, g, n in src['writes']:
        if a in HAND_WRITES:
            for na, ng, nn in HAND_WRITES[a]:
                put(na, ng, nn, 'hand %08X' % a)
            continue
        if a >= S_CODE_END:
            if a in DATA:
                put(DATA[a], g, n, 'data %08X' % a)
            else:
                bad.append('data %08X has no NHL 14 place' % a)
            continue
        na, st, nf, how = m.addr(a, g)
        if a in YEAR:
            base, n = YEAR[a]
            if base is not None and st.startswith('WORD') and m.N.word(na) == base:
                g, st = base, 'OK'
        elif st.startswith('WORD') and same_call(m, a, na):
            g, st = m.N.word(na), 'OK'   # a bl to the same function: NHL 14's offset is the game word
            print('  write %08X: a bl, NHL 14 %08X %08X -> %08X' % (a, na, g, n))
        if st != 'OK':
            bad.append('write %08X: %s (NHL 14 %s in %s, %s)' % (a, st, '%08X' % na if na else '-', '%08X' % nf if nf else '-', how))
            continue
        put(na, g, n, 'auto %08X' % a)
    for na, ng, nn in NEW_WRITES:
        put(na, ng, nn, 'new')

    for h, g, words in src['caves']:
        if h in HAND_CAVES:
            spec = HAND_CAVES[h]
            if spec is None:
                continue
            nh, ng, words = spec
        else:
            nh, st, nf, how = m.addr(h, g)
            ng = g
            if st.startswith('WORD') and h in REGAME and words[-1] == g:
                ng = m.N.word(nh)
                words = list(words[:-1]) + [ng]   # the cave ends with the hooked instruction: NHL 14's
                st = 'OK'
            elif st.startswith('WORD') and same_call(m, h, nh):
                ng, st = m.N.word(nh), 'OK'
                print('  cave %08X: hooks a bl, NHL 14 %08X %08X' % (h, nh, ng))
            if st != 'OK':
                bad.append('cave %08X: %s (NHL 14 %s in %s, %s)' % (h, st, '%08X' % nh if nh else '-', '%08X' % nf if nf else '-', how))
                continue
        words = list(words)
        if 0x3BA4000C in words and m.S.func_of(h)[0] == 0x00737C38:   # date converter: move 13 years (NHL 15 12)
            words[words.index(0x3BA4000C)] = 0x3BA4000D
        for k, w in CAVE_WORDS.get(h, {}).items():
            words[k] = w
        if h not in NO_REMAP:
            words = remap_cave(m, words, h, bad)
        caves[nh] = (nh, ng, words)
    for nh, ng, words in NEW_CAVES:
        caves[nh] = (nh, ng, words)

    for a, g, n in writes.values():
        if m.N.word(a) != g:
            bad.append('write %08X: NHL 14 has %08X, not %08X' % (a, m.N.word(a) or 0, g))
        if a in caves:
            bad.append('write %08X is also a cave hook' % a)
    for nh, ng, _w in caves.values():
        if m.N.word(nh) != ng:
            bad.append('cave %08X: NHL 14 has %08X, not %08X' % (nh, m.N.word(nh) or 0, ng))
    if bad:
        print('\n'.join(bad))
        sys.exit('%d problem(s), nothing written' % len(bad))
    out = {'source': 'Puck Peak 32 teams 0.29, NHL 15 1.01 form placed in NHL 14 1.01 by tools/nhl14_t32_patch.py',
           'writes': [list(v) for v in sorted(writes.values())],
           'caves': [list(v) for v in sorted(caves.values())]}
    path = os.path.join(WORK, 'nhl', 't32', 't32_patch_nhl14.json')
    json.dump(out, open(path, 'w'), indent=0)
    print('wrote %s: %d writes (%d data), %d caves' % (os.path.relpath(path, WORK), len(writes),
          sum(1 for a in writes if a >= N_CODE_END), len(caves)))


if __name__ == '__main__':
    main()
