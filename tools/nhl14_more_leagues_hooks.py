"""[NHL 14 #332] More leagues: NHL 15's hooks (tools/nhl15_more_leagues_hooks.py) put into NHL 14's
recompiled code. Twins found with tools/nhl14_map.py; each hooked body has NHL 15's shape and registers.

    NHL 15        NHL 14        what
    func_001662F0 func_002E0274 league -> code (table 0x01ADD388 / 0x01B280F8)
    func_0016630C func_002E0290 league -> name (table 0x0220B0E4 / 0x0225BBE8)
    func_002BD5F0 func_003EA138 Play Now league list (loop 0..14): new leagues with teams after it
    func_002BE118 func_003EAC60 Play Now league cycler: the name text of a new league
    func_0037093C func_00212A74 the league names array (0x022459C4 / 0x0224A2DC) -> the 32-entry copy
    func_0151B034 func_01580AE8 referee variant table: new leagues use the NHL's

    python -I tools/nhl14_more_leagues_hooks.py [--check]

Edits in place, bytes kept (the files are not UTF-8). Each anchor must occur once inside its function;
a file already hooked ([NHL14-332]) is left alone."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REC = os.path.normpath(os.path.join(HERE, '..', 'nhl', 'port', 'recompiled'))
TAG = b'[NHL14-332]'

EXT_GET = (b'extern "C" int nhl_more_leagues, nhl_league_trace; extern "C" uint32_t nhl_league_names_va, nhl_league_map_va; '
           b'extern "C" void nhl_league_trace_log(int, uint64_t, uint64_t);   /* [NHL14-332] */\n')

# (file, function, anchor line (stripped), 'before' | 'after' | 'entry', text)
HOOKS = [
    ('ppu_recomp_025.cpp', 'func_002E0274', None, 'decl', EXT_GET),
    ('ppu_recomp_025.cpp', 'func_002E0274', None, 'entry',
     b'    if (nhl_league_trace) nhl_league_trace_log(0, ctx->gpr[3], ctx->lr);   /* [NHL14-332] */\n'
     b'    if (nhl_more_leagues && (uint32_t)ctx->gpr[3] < 32u) { ctx->gpr[3] = (int64_t)(int32_t)vm_read32(nhl_league_map_va + ((uint32_t)ctx->gpr[3] << 2)); return; }   /* [NHL14-332] league code, ids 0..31 */\n'),
    ('ppu_recomp_025.cpp', 'func_002E0290', None, 'entry',
     b'    if (nhl_league_trace) nhl_league_trace_log(1, ctx->gpr[3], ctx->lr);   /* [NHL14-332] */\n'
     b'    if (nhl_more_leagues && (uint32_t)ctx->gpr[3] < 32u) { ctx->gpr[3] = vm_read32(nhl_league_names_va + ((uint32_t)ctx->gpr[3] << 2)); return; }   /* [NHL14-332] league name, ids 0..31 */\n'),
    ('ppu_recomp_033.cpp', 'func_003EA138', None, 'decl',
     b'extern "C" int nhl_more_leagues; extern "C" uint32_t nhl_league_extra_mask;   /* [NHL14-332] */\n'),
    ('ppu_recomp_033.cpp', 'func_003EA138',
     b'if (((int64_t)((int32_t)ctx->gpr[30]) < (int64_t)((int64_t)0xF))) goto loc_003EA9D8;', 'after',
     b'        if (nhl_more_leagues && nhl_league_extra_mask) {   /* [NHL14-332] the new leagues (22..31) that have teams, after 0..14 */\n'
     b'            uint32_t size = (uint32_t)ctx->gpr[31] + ((int32_t)ctx->gpr[28] == 0 ? 2u : 0u), n = 0;\n'
     b'            for (int lg = 22; lg < 32; lg++) n += (nhl_league_extra_mask >> lg) & 1;\n'
     b'            ctx->gpr[3] = ctx->gpr[25]; ctx->gpr[4] = (int64_t)(int32_t)(size + n);\n'
     b'            ctx->ctr = vm_read32(vm_read32(vm_read32(ctx->gpr[25] + 0x0) + 0x8) + 0x0);\n'
     b'            ctx->lr = 0x003EAA24; if (1) { ps3_indirect_call(ctx); DRAIN_TRAMPOLINE(ctx); }\n'
     b'            for (int lg = 22; lg < 32; lg++) {\n'
     b'                if (!((nhl_league_extra_mask >> lg) & 1)) continue;\n'
     b'                ctx->gpr[3] = ctx->gpr[25]; ctx->gpr[4] = ctx->gpr[31]; ctx->gpr[5] = (int64_t)lg;\n'
     b'                ctx->ctr = vm_read32(vm_read32(vm_read32(ctx->gpr[25] + 0x0) + 0xC) + 0x0);\n'
     b'                ctx->lr = 0x003EAA24; if (1) { ps3_indirect_call(ctx); DRAIN_TRAMPOLINE(ctx); }\n'
     b'                ctx->gpr[31] = (int64_t)(int32_t)((uint32_t)ctx->gpr[31] + 1);\n'
     b'            }\n'
     b'        }\n'),
    ('ppu_recomp_033.cpp', 'func_003EAC60', None, 'decl',
     b'extern "C" int nhl_league_trace, nhl_more_leagues; extern "C" void nhl_league_trace_log(int, uint64_t, uint64_t); '
     b'extern "C" void nhl_league_name_text(uint32_t, uint32_t);   /* [NHL14-332] */\n'),
    ('ppu_recomp_033.cpp', 'func_003EAC60', None, 'entry',
     b'    if (nhl_league_trace) nhl_league_trace_log(3, ctx->gpr[4], ctx->lr);   /* [NHL14-332] league cycler entry */\n'),
    ('ppu_recomp_033.cpp', 'func_003EAC60',
     b'ctx->lr = 0x003EADD4; if (1) { ps3_indirect_call(ctx); DRAIN_TRAMPOLINE(ctx); }', 'after',
     b'        if (nhl_more_leagues) nhl_league_name_text((uint32_t)(ctx->gpr[1] + 0x70), (uint32_t)ctx->gpr[30]);   /* [NHL14-332] new league names */\n'),
    ('ppu_recomp_018.cpp', 'func_00212A74', None, 'decl', EXT_GET),
    ('ppu_recomp_018.cpp', 'func_00212A74', None, 'entry',
     b'    if (nhl_league_trace) nhl_league_trace_log(2, ctx->gpr[4], ctx->lr);   /* [NHL14-332] */\n'),
    ('ppu_recomp_018.cpp', 'func_00212A74',
     b'{ uint64_t _a = ctx->gpr[24]; uint64_t _r = _a + (uint64_t)(int64_t)(-23844); ctx->gpr[24] = _r; }', 'after',
     b'        if (nhl_more_leagues) ctx->gpr[24] = nhl_league_names_va;   /* [NHL14-332] the 32-entry league names */\n'),
    ('ppu_recomp_207.cpp', 'func_01580AE8', None, 'decl', b'extern "C" int nhl_more_leagues;   /* [NHL14-332] */\n'),
    ('ppu_recomp_207.cpp', 'func_01580AE8', b'ctx->gpr[3] = vm_read16(ctx->gpr[3] + 0x5A);', 'after',
     b'        if (nhl_more_leagues && (uint32_t)ctx->gpr[3] >= 20u) ctx->gpr[3] = 0;   /* [NHL14-332] referee variant table covers leagues 0..18; new leagues use the NHL ref */\n'),
]


def func_range(lines, name):
    head = b'void ' + name.encode() + b'(ppu_context* ctx) {'
    s = [i for i, l in enumerate(lines) if l.rstrip(b'\r\n') == head]
    if len(s) != 1:
        sys.exit('%s: %d definitions' % (name, len(s)))
    e = s[0] + 1
    while lines[e].rstrip(b'\r\n') != b'}':
        e += 1
    return s[0], e


def main():
    check = '--check' in sys.argv
    files = {}
    for f, *_ in HOOKS:
        files.setdefault(f, None)
    for f in files:
        p = os.path.join(REC, f)
        data = open(p, 'rb').read()
        if TAG in data:
            print('%s: already hooked, left alone' % f)
            continue
        nl = b'\r\n' if b'\r\n' in data[:4096] else b'\n'
        lines = data.splitlines(keepends=True)
        ins = []   # (index, text): insert before line index
        for hf, fn, anchor, where, text in HOOKS:
            if hf != f:
                continue
            s, e = func_range(lines, fn)
            text = text.replace(b'\n', nl)
            if where == 'decl':
                ins.append((s, text))
            elif where == 'entry':
                ins.append((s + 1, text))
            else:
                hit = [i for i in range(s, e) if lines[i].strip() == anchor]
                if len(hit) != 1:
                    sys.exit('%s %s: anchor found %d times: %s' % (f, fn, len(hit), anchor.decode()))
                ins.append((hit[0] + 1 if where == 'after' else hit[0], text))
        for i, t in sorted(ins, key=lambda x: x[0], reverse=True):
            lines.insert(i, t)
        print('%s: %d hook(s)%s' % (f, len(ins), ' (check only)' if check else ''))
        if not check:
            open(p, 'wb').write(b''.join(lines))


if __name__ == '__main__':
    main()
