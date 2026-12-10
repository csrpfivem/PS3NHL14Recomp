"""[NHL-T32 bagm] Be a GM with 32 teams: two hand edits to the generated nhl/port/nhl_t32_funcs.cpp.
Run after tools/nhl_t32_extract.py --nhl14 (idempotent, latin-1 safe):
  python -I tools/nhl_t32_bagm.py [path to nhl_t32_funcs.cpp]
1. func_00178EB4_t32: NHL 14's own six AHL divisions with all 32 clubs (Puck Peak's builder makes
   Legacy's four; season end, playoff brackets and the new season look up all six).
   nhl/port/nhl_t32_roster.cpp kFarmDivs matches.
2. func_003D70B4_t32: the draft's playoff round comes from the team manager (*0x02234478) when the
   standings query reads 0 (otherwise picks 17-32 are garbage and the draft crashes).
"""
import os, sys
p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'nhl', 'port', 'nhl_t32_funcs.cpp')
t = open(p, 'rb').read().decode('latin-1')
nl = '\r\n' if '\r\n' in t[:5000] else '\n'

# 1
NEW = "loc_00178F5C:\n        {   /* [NHL-T32 bagm] NHL 14's own six AHL divisions (12, 13, 15 / 10, 11, 14) with all 32 clubs, in place of\n             * Puck Peak's four (Legacy's AHL has four): NHL 14's season-end awards (func_00104898), playoff brackets\n             * and new-season setup (func_00257B90) look up all six -> null groups -> heap damage, stalls (#BaGM).\n             * The clubs of Puck Peak's divisions, split: Central 7 -> 12 + one to 13, Pacific 10 -> 13 + 15,\n             * North 7 -> 10 + two to 11, Atlantic 8 -> 11 + 14. -1 / -2 = the roster's Coachella Valley / Henderson\n             * (nhl_t32_farm; the roster converter puts them in division 13). nhl_t32_roster.cpp kFarmDivs matches. */\n            const uint32_t sp = (uint32_t)ctx->gpr[1];\n            const uint32_t A = sp + 0xBC, B = sp + 0xD8, C = sp + 0xF4, X = sp + 0x84, Y = sp + 0xA0;\n            struct Div { int id, n, c[6]; };\n            static const Div kDiv[6] = {\n                { 12, 6, { 52, 38, 41, 44, 45, 50 } }, { 13, 6, { 58, 60, 33, 56, -1, -2 } }, { 15, 5, { 37, 46, 53, 54, 55 } },\n                { 10, 5, { 36, 39, 40, 43, 48 } },     { 11, 5, { 47, 61, 34, 42, 35 } },     { 14, 5, { 51, 49, 57, 59, 32 } } };\n            auto fill = [&](uint32_t d, const Div& v) {\n                ctx->gpr[3] = d; ctx->lr = 0x00178F8C; func_003009F8(ctx); DRAIN_TRAMPOLINE(ctx);\n                vm_write32(d, (uint32_t)v.id);\n                ctx->gpr[3] = d; ctx->gpr[4] = (uint64_t)v.n; ctx->gpr[5] = sp + 0x70;   /* the list is rewritten below */\n                ctx->lr = 0x00178FA8; func_00301124(ctx); DRAIN_TRAMPOLINE(ctx);\n                const uint32_t arr = vm_read32(d + 8);\n                for (int i = 0; i < v.n; i++) vm_write32(arr + 4 * i, (uint32_t)(v.c[i] < 0 ? nhl_t32_farm[-v.c[i] - 1] : v.c[i]));\n            };\n            for (int k = 0; k < 2; k++) {\n                fill(A, kDiv[3 * k]); fill(B, kDiv[3 * k + 1]); fill(C, kDiv[3 * k + 2]);\n                const uint32_t cf = k ? Y : X;\n                vm_write32(cf, k ? 9u : 8u);\n                ctx->gpr[3] = cf; ctx->gpr[4] = 3; ctx->gpr[5] = A;\n                ctx->lr = k ? 0x00179148 : 0x00179058; func_003011E4(ctx); DRAIN_TRAMPOLINE(ctx);\n            }\n        }\n"
if "[NHL-T32 bagm] NHL 14's own six AHL divisions" not in t:
    start = t.index('void func_00178EB4_t32(ppu_context* ctx) {')
    a = t.index('loc_00178F5C:' + nl, start)
    b = t.index('        if (((int64_t)((int32_t)ctx->gpr[31]) == (int64_t)((int64_t)0))) goto loc_00179190;', a)
    t = t[:a] + NEW.replace('\n', nl) + t[b:]

# 2
HELPER = "/* [NHL-T32 bagm] The draft order (func_003D70B4_t32) splits the teams by their standings query's column 135, the\n * playoff round reached (team record +0xC4). Puck Peak's patch sends Be a GM's draft down that standings path\n * (0x3D71B4 bl -> li r3,0), but in NHL 14 the query's team records always read 0 there: every team counted as\n * a non-playoff team, picks 17-32 were stack garbage (generic logos, the same player drafted again, then a\n * crash). The playoffs write the round into the team manager's records (func_0030A390 -> func_000DA408, the\n * manager at *0x02234478: +0x18 records of 200 bytes, team id at +8, round at +0xC4, +0x1C count), so a 0\n * from the query is replaced by the manager's value for that row's team. */\nstatic void t32_draft_playoff_round(ppu_context* ctx, uint32_t query)\n{\n    const uint32_t at = (uint32_t)ctx->gpr[1] + 0x284;   /* func_003B3360's result word */\n    if (vm_read32(at) != 0) return;\n    const int row = (int)ctx->gpr[30];\n    const uint32_t map = vm_read32(query + 0x5C), rows = vm_read32(query + 0x24);\n    if (!map || !rows) return;\n    const uint32_t rec = vm_read32(rows + 24 * vm_read32(map + 4 * row) + 0x10);\n    const uint32_t mgr = vm_read32(0x02234478);\n    if (!rec || !mgr) return;\n    const uint32_t team = vm_read8(rec + 8), n = vm_read32(mgr + 0x1C), arr = vm_read32(mgr + 0x18);\n    for (uint32_t i = 0; i < n && i < 1024; i++)\n        if (vm_read8(arr + 200 * i + 8) == team) { vm_write32(at, vm_read8(arr + 200 * i + 0xC4)); return; }\n}\n\n"
CALL = '        t32_draft_playoff_round(ctx, (uint32_t)ctx->gpr[%d]);   /* [NHL-T32 bagm] */'
if 'static void t32_draft_playoff_round' not in t:
    sig = 'void func_003D70B4_t32(ppu_context* ctx) {'
    assert t.count(sig) == 1
    t = t.replace(sig, HELPER.replace('\n', nl) + sig, 1)
for lr, reg in (('0x003D7408', 25), ('0x003D7740', 27)):
    a = '        ctx->lr = %s; func_003B3360(ctx); DRAIN_TRAMPOLINE(ctx);' % lr
    assert t.count(a) == 1, lr
    if (a + nl + CALL % reg) not in t:
        t = t.replace(a, a + nl + CALL % reg)
open(p, 'wb').write(t.encode('latin-1'))
print('nhl_t32_funcs.cpp: Be a GM 32-team edits in place')
