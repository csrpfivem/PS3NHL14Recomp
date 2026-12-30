"""[NHL 14 #333-#339] Team packs: tools/nhl15_league_hooks.py carried to NHL 14 by tools/nhl14_league_hooks_gen.py
(generated: run that again rather than editing this). NHL 14 group table offset: 0xA74.

    python -I tools/nhl14_league_hooks.py [--check]
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REC = os.path.normpath(os.path.join(HERE, '..', 'nhl', 'port', 'recompiled'))
MARK = re.compile(rb'\[NHL14-33[3-9]\]')

# func: NHL 15 function (the _t32 copy in nhl/port/nhl_t32_funcs.cpp when t32); ops: (line index from the
# function's opening line, old lines (stripped; [] = insert before that line), new lines); wrap: the
# hand-written function that replaces it (the lifted one becomes static func_X_game).
HOOKS = [{'func': 'func_000CE67C',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-401] */'],
  'ops': [(259,
           ['vm_write8(ctx->gpr[1] + 0x13E, ctx->gpr[4]);'],
           ['vm_write8(ctx->gpr[1] + 0x13E, ctx->gpr[4]); if (nhl_more_teams) vm_write8(ctx->gpr[1] + 0x13F, nhl_tid_hi2(vm_read32(ctx->gpr[1] + 0xF8), ctx->gpr[4]));   /* [NHL14-401] season team record: +8 key, +0xA real slot */'])],
  'file': 'ppu_recomp_008.cpp'},
 {'func': 'func_001A1598',
  't32': False,
  'decls': ['extern "C" int nhl_loc_teams; extern "C" int nhl_loc_team_text(uint32_t out, uint32_t key, uint32_t size);   /* [NHL14-333] */',
            'extern "C" void nhl_team_text_seen(uint32_t out, uint32_t key, uint32_t size);   /* [NHL14-339] */'],
  'ops': [],
  'file': 'ppu_recomp_015.cpp',
  'wrap': ['void func_001A1598(ppu_context* ctx) {',
           '        if (nhl_loc_teams && (uint32_t)ctx->gpr[5] && nhl_loc_team_text((uint32_t)ctx->gpr[4], (uint32_t)ctx->gpr[5], (uint32_t)ctx->gpr[6])) { '
           "ctx->gpr[3] = 1; return; }   /* [NHL14-333] team packs' names */",
           '        const uint32_t out = (uint32_t)ctx->gpr[4], key = (uint32_t)ctx->gpr[5], size = (uint32_t)ctx->gpr[6];',
           '        func_001A1598_game(ctx); DRAIN_TRAMPOLINE(ctx);',
           "        if (key && (uint32_t)ctx->gpr[3]) nhl_team_text_seen(out, key, size);   /* [NHL14-339] the game's own team texts, noted for "
           'tools/nhl_teams_ini.py */',
           '}']},
 {'func': 'func_001D733C',
  't32': False,
  'decls': ['extern "C" uint32_t nhl_group_tab;   /* [NHL14-335] nhl_groups.cpp */'],
  'ops': [(164,
           ['{ uint64_t _a = ctx->gpr[23]; uint64_t _r = _a + (uint64_t)(int64_t)(0xA74); ctx->gpr[23] = _r; ctx->xer = (ctx->xer & ~(1u << 29)) | ((_r < _a) '
            '? (1u << 29) : 0u); }'],
           ['{ uint64_t _a = ctx->gpr[22]; uint64_t _r = _a + (uint64_t)(int64_t)(0); ctx->gpr[22] = _r; ctx->xer = (ctx->xer & ~(1u << 29)) | ((_r < _a) ? '
            '(1u << 29) : 0u); } if (nhl_group_tab) ctx->gpr[22] = nhl_group_tab;   /* [NHL14-335] group table -> 64-entry copy */'])],
  'file': 'ppu_recomp_017.cpp'},
 {'func': 'func_001D7340',
  't32': False,
  'decls': ['extern "C" uint32_t nhl_group_tab;   /* [NHL14-335] nhl_groups.cpp */'],
  'ops': [(163,
           ['{ uint64_t _a = ctx->gpr[23]; uint64_t _r = _a + (uint64_t)(int64_t)(0xA74); ctx->gpr[23] = _r; ctx->xer = (ctx->xer & ~(1u << 29)) | ((_r < _a) '
            '? (1u << 29) : 0u); }'],
           ['{ uint64_t _a = ctx->gpr[22]; uint64_t _r = _a + (uint64_t)(int64_t)(0); ctx->gpr[22] = _r; ctx->xer = (ctx->xer & ~(1u << 29)) | ((_r < _a) ? '
            '(1u << 29) : 0u); } if (nhl_group_tab) ctx->gpr[22] = nhl_group_tab;   /* [NHL14-335] group table -> 64-entry copy */'])],
  'file': 'ppu_recomp_017.cpp'},
 {'func': 'func_00301C88',
  't32': False,
  'decls': ['extern "C" uint32_t nhl_group_tab;   /* [NHL14-335] nhl_groups.cpp */'],
  'ops': [(18,
           ['{ uint64_t _a = ctx->gpr[3]; uint64_t _r = _a + (uint64_t)(int64_t)(0xA74); ctx->gpr[3] = _r; }'],
           ['{ uint64_t _a = ctx->gpr[3]; uint64_t _r = _a + (uint64_t)(int64_t)(0); ctx->gpr[3] = _r; } if (nhl_group_tab) ctx->gpr[3] = nhl_group_tab;   /* '
            '[NHL14-335] group table -> 64-entry copy */'])],
  'file': 'ppu_recomp_026.cpp'},
 {'func': 'func_00304308',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(28,
           [],
           ['if (nhl_more_teams && (int32_t)ctx->gpr[3] == 0) goto loc_00304394;   /* [NHL14-333] outside a league mode (func_00223F10 == 0) skip the '
            'byte-keyed team cache; Season keeps league-local ids there (#334, tmplay47-51) */']),
          (200,
           ['vm_write8(ctx->gpr[30] + 0x8, ctx->gpr[5]);'],
           ['vm_write8(ctx->gpr[30] + 0x8, ctx->gpr[5]); if (nhl_more_teams) vm_write8(ctx->gpr[30] + 0xB, nhl_tid_hi(ctx->gpr[5]));   /* [NHL14-333] 9-bit '
            'team id */'])],
  'file': 'ppu_recomp_026.cpp'},
 {'func': 'func_00304F04',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(1,
           [],
           ['if (nhl_more_teams) { const uint64_t a3 = ctx->gpr[3], a4 = ctx->gpr[4], a5 = ctx->gpr[5], lr0 = ctx->lr; ctx->lr = 0x00304F08; '
            'func_00223F10(ctx); DRAIN_TRAMPOLINE(ctx); const int lg = (int32_t)ctx->gpr[3] != 0; ctx->gpr[3] = a3; ctx->gpr[4] = a4; ctx->gpr[5] = a5; '
            'ctx->lr = lr0; if (!lg) { func_00304308(ctx); ctx->gpr[3] = 1; return; } }   /* [NHL14-333] new team slots (252+) bypass the byte-keyed team '
            'cache (#334) */'])],
  'file': 'ppu_recomp_026.cpp'},
 {'func': 'func_00305070',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */', 'extern "C" unsigned nhl_team_cap;   /* [NHL14-335] nhl_roster.cpp */'],
  'ops': [(59, ['ctx->gpr[23] = vm_read8(ctx->gpr[1] + 0x7A);'], ['ctx->gpr[23] = nhl_tid_a(ctx->gpr[1] + 0x7A);   /* [NHL14-333] 9-bit team id */']),
          (101,
           [],
           ['if (nhl_more_teams && (int32_t)ctx->gpr[3] == 0) {   /* [NHL14-333] outside a league mode (r3 = func_00223F10 == 0) build the team from the '
            'roster: the cache is byte-keyed (#334) */',
            'ctx->gpr[3] = ctx->gpr[28] | 0x0; ctx->gpr[4] = ctx->gpr[20] | 0x0; ctx->gpr[5] = ctx->gpr[27] | 0x0;',
            'ctx->lr = 0x003051B0; func_00304308(ctx); DRAIN_TRAMPOLINE(ctx);',
            'ctx->gpr[26] = (int64_t)(int32_t)(1); goto loc_00305240;',
            '}']),
          (166,
           ['vm_write8(ctx->gpr[3] + 0x8, ctx->gpr[20]);'],
           ['vm_write8(ctx->gpr[3] + 0x8, ctx->gpr[20]); if (nhl_more_teams) vm_write8(ctx->gpr[3] + 0xB, nhl_tid_hi2(ctx->gpr[20], ctx->gpr[23]));   /* [NHL14-333] 9-bit '
            'team id */']),
          (195,
           [],
           ['if (nhl_more_teams && nhl_team_cap > 246) { const int32_t se = (int32_t)ctx->gpr[30] - (int32_t)(nhl_team_cap - 246); if (se >= 200 && se < 246 '
            '&& (int32_t)ctx->gpr[20] == se) ctx->gpr[20] = 246; }   /* [NHL14-335] the count is ACTIVE teams (NHL 15 stock: active teams first, inactive '
            'custom slots up to 245 last); pack slots 246+ come after the inactive block: jump there (Legacy: Play Now showed only the first pack slots) */'])],
  'file': 'ppu_recomp_026.cpp'},
 {'func': 'func_00306A8C',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(41, ['ctx->gpr[4] = vm_read8(ctx->gpr[1] + 0x142);'], ['ctx->gpr[4] = nhl_tid_a(ctx->gpr[1] + 0x142);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_026.cpp'},
 {'func': 'func_00306C5C',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(23, ['ctx->gpr[3] = vm_read8(ctx->gpr[1] + 0x7A);'], ['ctx->gpr[3] = nhl_tid_a(ctx->gpr[1] + 0x7A);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_026.cpp'},
 {'func': 'func_00306E08',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(83, ['ctx->gpr[31] = vm_read8(ctx->gpr[1] + 0x20A);'], ['ctx->gpr[31] = nhl_tid_a(ctx->gpr[1] + 0x20A);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_026.cpp'},
 {'func': 'func_00307E6C',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(639, ['ctx->gpr[4] = vm_read8(ctx->gpr[1] + 0x3F2);'], ['ctx->gpr[4] = nhl_tid_a(ctx->gpr[1] + 0x3F2);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_026.cpp'},
 {'func': 'func_0030A580',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(84, ['ctx->gpr[4] = vm_read8(ctx->gpr[30] + 0xA);'], ['ctx->gpr[4] = nhl_tid_a(ctx->gpr[30] + 0xA);   /* [NHL14-333] 9-bit team id */']),
          (1781, ['ctx->gpr[4] = vm_read8(ctx->gpr[30] + 0xA);'], ['ctx->gpr[4] = nhl_tid_a(ctx->gpr[30] + 0xA);   /* [NHL14-333] 9-bit team id */']),
          (1823, ['ctx->gpr[4] = vm_read8(ctx->gpr[30] + 0xA);'], ['ctx->gpr[4] = nhl_tid_a(ctx->gpr[30] + 0xA);   /* [NHL14-333] 9-bit team id */']),
          (1867, ['ctx->gpr[4] = vm_read8(ctx->gpr[30] + 0xA);'], ['ctx->gpr[4] = nhl_tid_a(ctx->gpr[30] + 0xA);   /* [NHL14-333] 9-bit team id */']),
          (1916, ['ctx->gpr[4] = vm_read8(ctx->gpr[30] + 0xA);'], ['ctx->gpr[4] = nhl_tid_a(ctx->gpr[30] + 0xA);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_026.cpp'},
 {'func': 'func_0030C5A4',
  't32': False,
  'decls': ['extern "C" int nhl_jersey_name_text(uint32_t obj, uint32_t out, uint32_t size); extern "C" void nhl_jersey_name_seen(uint32_t obj, uint32_t out, '
            'uint32_t size);   /* [NHL14-338] */'],
  'ops': [],
  'file': 'ppu_recomp_026.cpp',
  'wrap': ["void func_0030C5A4(ppu_context* ctx) {   /* [NHL14-338] a jersey's name (select screen): the jersey blocks' names first; the game's own are noted "
           '*/',
           '        const uint32_t obj = (uint32_t)ctx->gpr[3], out = (uint32_t)ctx->gpr[4], size = (uint32_t)ctx->gpr[5];',
           '        if (nhl_jersey_name_text(obj, out, size)) return;',
           '        func_0030C5A4_game(ctx); DRAIN_TRAMPOLINE(ctx);',
           '        nhl_jersey_name_seen(obj, out, size);',
           '}']},
 {'func': 'func_0030C788',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(77, ['ctx->gpr[29] = vm_read8(ctx->gpr[1] + 0x18E);'], ['ctx->gpr[29] = nhl_tid_a(ctx->gpr[1] + 0x18E);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_026.cpp'},
 {'func': 'func_0030DC64',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(55, ['ctx->gpr[24] = vm_read8(ctx->gpr[1] + 0x186);'], ['ctx->gpr[24] = nhl_tid_a(ctx->gpr[1] + 0x186);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_026.cpp'},
 {'func': 'func_0030F74C',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(226, ['ctx->gpr[8] = vm_read8(ctx->gpr[1] + 0xE6);'], ['ctx->gpr[8] = nhl_tid_a(ctx->gpr[1] + 0xE6);   /* [NHL14-333] 9-bit team id */']),
          (367, ['ctx->gpr[21] = vm_read8(ctx->gpr[1] + 0x1AE);'], ['ctx->gpr[21] = nhl_tid_a(ctx->gpr[1] + 0x1AE);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_027.cpp'},
 {'func': 'func_002BBA7C',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(32, ['ctx->gpr[29] = vm_read8(ctx->gpr[28] + 0x8);'], ['ctx->gpr[29] = nhl_tid_8(ctx->gpr[28] + 0x8);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_024.cpp'},
 {'func': 'func_002CD928',
  't32': False,
  'decls': ['extern "C" int nhl_sim_pick_stuck(ppu_context* ctx);   /* [NHL14-335] sim-pick guard nhl_groups.cpp */'],
  'ops': [(1, [], ['int _pick_spin = 0;   /* [NHL14-335] sim-pick guard */']),
          (59, [], ['if (++_pick_spin > 5000 && nhl_sim_pick_stuck(ctx)) { _pick_spin = 0; goto loc_002CD9F8; }   /* [NHL14-335] sim-pick guard */'])],
  'file': 'ppu_recomp_024.cpp'},
 {'func': 'func_0049F078',
  't32': False,
  'decls': ['extern "C" uint32_t nhl_group_tab;   /* [NHL14-335] nhl_groups.cpp */'],
  'ops': [(269,
           ['{ uint64_t _a = ctx->gpr[7]; uint64_t _r = _a + (uint64_t)(int64_t)(0xA74); ctx->gpr[7] = _r; }'],
           ['{ uint64_t _a = ctx->gpr[7]; uint64_t _r = _a + (uint64_t)(int64_t)(0); ctx->gpr[7] = _r; } if (nhl_group_tab) ctx->gpr[7] = nhl_group_tab;   /* '
            '[NHL14-335] group table -> 64-entry copy */'])],
  'file': 'ppu_recomp_039.cpp'},
 {'func': 'func_0049F080',
  't32': False,
  'decls': ['extern "C" uint32_t nhl_group_tab;   /* [NHL14-335] nhl_groups.cpp */'],
  'ops': [(267,
           ['{ uint64_t _a = ctx->gpr[7]; uint64_t _r = _a + (uint64_t)(int64_t)(0xA74); ctx->gpr[7] = _r; }'],
           ['{ uint64_t _a = ctx->gpr[7]; uint64_t _r = _a + (uint64_t)(int64_t)(0); ctx->gpr[7] = _r; } if (nhl_group_tab) ctx->gpr[7] = nhl_group_tab;   /* '
            '[NHL14-335] group table -> 64-entry copy */'])],
  'file': 'ppu_recomp_039.cpp'},
 {'func': 'func_0038F5E4',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(79, ['ctx->gpr[6] = vm_read8(ctx->gpr[6] + 0x0);'], ['ctx->gpr[6] = nhl_tid_8(ctx->gpr[6] + 0x0);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_030.cpp'},
 {'func': 'func_003A2730',
  't32': False,
  'decls': ['extern "C" uint32_t nhl_group_tab;   /* [NHL14-335] nhl_groups.cpp */'],
  'ops': [(41,
           ['{ uint64_t _a = ctx->gpr[27]; uint64_t _r = _a + (uint64_t)(int64_t)(0xA74); ctx->gpr[27] = _r; }'],
           ['{ uint64_t _a = ctx->gpr[27]; uint64_t _r = _a + (uint64_t)(int64_t)(0); ctx->gpr[27] = _r; } if (nhl_group_tab) ctx->gpr[27] = nhl_group_tab;   '
            '/* [NHL14-335] group table -> 64-entry copy */'])],
  'file': 'ppu_recomp_031.cpp'},
 {'func': 'func_00160B20',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */', 'extern "C" int nhl_slot_ok(ppu_context* ctx, uint32_t site);   /* [NHL14-333] */'],
  'ops': [(94, ['ctx->gpr[5] = vm_read8(ctx->gpr[1] + 0x2AA);'], ['ctx->gpr[5] = nhl_tid_a(ctx->gpr[1] + 0x2AA);   /* [NHL14-333] 9-bit team id */']),
          (539,
           ['ctx->lr = 0x00161350; func_0015FF64(ctx); DRAIN_TRAMPOLINE(ctx);'],
           ['if (nhl_slot_ok(ctx, 0x00161350)) { ctx->lr = 0x00161350; func_0015FF64(ctx); DRAIN_TRAMPOLINE(ctx); }   /* [NHL14-333] slot 60+ would overrun '
            'the team record */']),
          (554,
           ['ctx->lr = 0x00161388; func_0015FF64(ctx); DRAIN_TRAMPOLINE(ctx);'],
           ['if (nhl_slot_ok(ctx, 0x00161388)) { ctx->lr = 0x00161388; func_0015FF64(ctx); DRAIN_TRAMPOLINE(ctx); }   /* [NHL14-333] slot 60+ would overrun '
            'the team record */']),
          (574,
           ['ctx->lr = 0x001613D8; func_0015F970(ctx); DRAIN_TRAMPOLINE(ctx);'],
           ['if (nhl_slot_ok(ctx, 0x001613D8)) { ctx->lr = 0x001613D8; func_0015F970(ctx); DRAIN_TRAMPOLINE(ctx); }   /* [NHL14-333] slot 60+ would overrun '
            'the team record */']),
          (589,
           ['ctx->lr = 0x00161410; func_0015F970(ctx); DRAIN_TRAMPOLINE(ctx);'],
           ['if (nhl_slot_ok(ctx, 0x00161410)) { ctx->lr = 0x00161410; func_0015F970(ctx); DRAIN_TRAMPOLINE(ctx); }   /* [NHL14-333] slot 60+ would overrun '
            'the team record */'])],
  'file': 'ppu_recomp_013.cpp'},
 {'func': 'func_001794F8',
  't32': False,
  'decls': ['extern "C" int nhl_more_leagues; extern "C" int nhl_pack_tree(ppu_context*, int, uint32_t, uint32_t);   /* [NHL14-335] nhl_groups.cpp */'],
  'ops': [(22,
           [],
           ['if (nhl_more_leagues && (int32_t)ctx->gpr[6] >= 22 && nhl_pack_tree(ctx, (int32_t)ctx->gpr[6], (uint32_t)ctx->gpr[31], (uint32_t)ctx->gpr[5])) '
            'goto loc_00179724;   /* [NHL14-335] pack league: its own group tree + team list */'])],
  'file': 'ppu_recomp_014.cpp'},
 {'func': 'func_00179B14',
  't32': False,
  'decls': ['extern "C" int nhl_more_leagues; extern "C" int nhl_pack_tree(ppu_context*, int, uint32_t, uint32_t);   /* [NHL14-335] nhl_groups.cpp */'],
  'ops': [(31,
           [],
           ['if (nhl_more_leagues && (int32_t)ctx->gpr[4] >= 22 && (int32_t)ctx->gpr[4] <= 31) ctx->gpr[4] = 0;   /* [NHL14-335] pack league: the NHL rules '
            '*/'])],
  'file': 'ppu_recomp_014.cpp'},
 {'func': 'func_0017A720',
  't32': False,
  'decls': ['extern "C" int nhl_more_leagues;   /* [NHL14-335] */'],
  'ops': [(87,
           [],
           ['if (nhl_more_leagues && (int32_t)ctx->gpr[4] >= 22 && (int32_t)ctx->gpr[4] <= 31) ctx->gpr[4] = 0;   /* [NHL14-335] pack league: the NHL defaults '
            '(was all zeros) */'])],
  'file': 'ppu_recomp_014.cpp'},
 {'func': 'func_00227F84',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(38, ['ctx->gpr[3] = vm_read8(ctx->gpr[1] + 0x10C);'], ['ctx->gpr[3] = nhl_tid_8(ctx->gpr[1] + 0x10C);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_019.cpp'},
 {'func': 'func_00263490',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(246, ['ctx->gpr[16] = vm_read8(ctx->gpr[1] + 0x2A2);'], ['ctx->gpr[16] = nhl_tid_a(ctx->gpr[1] + 0x29E);   /* [NHL14-333] 9-bit team id */']),
          (250, ['ctx->gpr[3] = vm_read8(ctx->gpr[1] + 0x2A2);'], ['ctx->gpr[3] = nhl_tid_a(ctx->gpr[1] + 0x29E);   /* [NHL14-333] 9-bit team id */']),
          (295, ['ctx->gpr[3] = vm_read8(ctx->gpr[1] + 0x2A2);'], ['ctx->gpr[3] = nhl_tid_a(ctx->gpr[1] + 0x29E);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_021.cpp'},
 {'func': 'func_00273C40',
  't32': False,
  'decls': ['extern "C" uint32_t nhl_season_league_fix(uint32_t);   /* [NHL14-335] nhl_t32.cpp */'],
  'ops': [(1054,
           ['ctx->gpr[4] = vm_read32(ctx->gpr[20] + 0x2AC);'],
           ['ctx->gpr[4] = nhl_season_league_fix(vm_read32(ctx->gpr[20] + 0x2AC));   /* [NHL14-335] pack league: the Season menu pick */'])],
  'file': 'ppu_recomp_021.cpp'},
 {'func': 'func_0028F0F4',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(33, ['ctx->gpr[4] = vm_read8(ctx->gpr[1] + 0x172);'], ['ctx->gpr[4] = nhl_tid_a(ctx->gpr[1] + 0x172);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_022.cpp'},
 {'func': 'func_002F456C',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(8, ['ctx->gpr[3] = vm_read8(ctx->gpr[1] + 0x78);'], ['ctx->gpr[3] = nhl_tid_8(ctx->gpr[1] + 0x78);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_026.cpp'},
 {'func': 'func_001E8560',
  't32': False,
  'decls': ['extern "C" uint32_t nhl_group_tab;   /* [NHL14-335] nhl_groups.cpp */'],
  'ops': [(141,
           ['{ uint64_t _a = ctx->gpr[4]; uint64_t _r = _a + (uint64_t)(int64_t)(0xA74); ctx->gpr[27] = _r; }'],
           ['{ uint64_t _a = ctx->gpr[4]; uint64_t _r = _a + (uint64_t)(int64_t)(0); ctx->gpr[27] = _r; } if (nhl_group_tab) ctx->gpr[27] = nhl_group_tab;   '
            '/* [NHL14-335] group table -> 64-entry copy */']),
          (395,
           ['{ uint64_t _a = ctx->gpr[5]; uint64_t _r = _a + (uint64_t)(int64_t)(0xA74); ctx->gpr[24] = _r; }'],
           ['{ uint64_t _a = ctx->gpr[5]; uint64_t _r = _a + (uint64_t)(int64_t)(0); ctx->gpr[24] = _r; } if (nhl_group_tab) ctx->gpr[24] = nhl_group_tab;   '
            '/* [NHL14-335] group table -> 64-entry copy */'])],
  'file': 'ppu_recomp_017.cpp'},
 {'func': 'func_0040BB60',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(112,
           ['ctx->gpr[6] = vm_read8(ctx->gpr[5] + 0x88);'],
           ['ctx->gpr[6] = nhl_tid_8(ctx->gpr[5] + 0x88);   /* [NHL14-335] 9-bit team id (Season branch; #333 did the other one) */']),
          (140,
           ['ctx->gpr[5] = vm_read8(ctx->gpr[5] + 0x88);'],
           ['ctx->gpr[5] = nhl_tid_8(ctx->gpr[5] + 0x88);   /* [NHL14-335] 9-bit team id (Season Select Team rows) */']),
          (217, ['ctx->gpr[6] = vm_read8(ctx->gpr[6] + 0x0);'], ['ctx->gpr[6] = nhl_tid_8(ctx->gpr[6] + 0x0);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_034.cpp'},
 {'func': 'func_001EBE80',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(209, ['ctx->gpr[4] = vm_read8(ctx->gpr[1] + 0x8C);'], ['ctx->gpr[4] = nhl_tid_8(ctx->gpr[1] + 0x8C);   /* [NHL14-335] 9-bit team id */']),
          (218, ['ctx->gpr[4] = vm_read8(ctx->gpr[1] + 0x8C);'], ['ctx->gpr[4] = nhl_tid_8(ctx->gpr[1] + 0x8C);   /* [NHL14-335] 9-bit team id */']),
          (295, ['ctx->gpr[5] = vm_read8(ctx->gpr[1] + 0x8C);'], ['ctx->gpr[5] = nhl_tid_8(ctx->gpr[1] + 0x8C);   /* [NHL14-335] 9-bit team id */'])],
  'file': 'ppu_recomp_017.cpp'},
 {'func': 'func_001EC54C',
  't32': False,
  'decls': ['extern "C" uint32_t nhl_league_type_lookup(uint32_t va, uint32_t value, uint32_t obj); /* [NHL14-334] nhl_t32.cpp */'],
  'ops': [(166,
           ['ctx->gpr[5] = vm_read32((ctx->gpr[3] + ctx->gpr[6]));'],
           ['ctx->gpr[5] = nhl_league_type_lookup((uint32_t)(ctx->gpr[3] + ctx->gpr[6]), (uint32_t)ctx->gpr[6] >> 2, (uint32_t)ctx->gpr[29]); /* [NHL14-334] '
            '*/']),
          (168, ['ctx->gpr[6] = vm_read32((ctx->gpr[3] + ctx->gpr[6]));'], ['ctx->gpr[6] = ctx->gpr[5];']),
          (276,
           ['ctx->gpr[3] = vm_read32((ctx->gpr[3] + ctx->gpr[6]));'],
           ['ctx->gpr[3] = nhl_league_type_lookup((uint32_t)(ctx->gpr[3] + ctx->gpr[6]), (uint32_t)ctx->gpr[6] >> 2, (uint32_t)ctx->gpr[29]); /* [NHL14-334] '
            '*/'])],
  'file': 'ppu_recomp_017.cpp'},
 {'func': 'func_002072B4',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(38, ['ctx->gpr[29] = vm_read8(ctx->gpr[1] + 0x78);'], ['ctx->gpr[29] = nhl_tid_8(ctx->gpr[1] + 0x78);   /* [NHL14-335] 9-bit team id */'])],
  'file': 'ppu_recomp_018.cpp'},
 {'func': 'func_00209414',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(110, ['ctx->gpr[4] = vm_read8(ctx->gpr[1] + 0x160);'], ['ctx->gpr[4] = nhl_tid_8(ctx->gpr[1] + 0x160);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_018.cpp'},
 {'func': 'func_0021EBB4',
  't32': False,
  'decls': ['extern "C" uint64_t nhl_clinch_status(ppu_context* ctx, uint32_t view, int team, uint64_t v);   /* [NHL14-335] */'],
  'ops': [(48,
           [],
           ['ctx->gpr[3] = nhl_clinch_status(ctx, (uint32_t)ctx->gpr[29], (int)(int32_t)ctx->gpr[30], ctx->gpr[3]);   /* [NHL14-335] pack-league clinch '
            'letters */'])],
  'file': 'ppu_recomp_019.cpp'},
 {'func': 'func_003B5258',
  't32': False,
  'decls': ['extern "C" uint32_t nhl_group_tab;   /* [NHL14-335] nhl_groups.cpp */'],
  'ops': [(58,
           ['{ uint64_t _a = ctx->gpr[4]; uint64_t _r = _a + (uint64_t)(int64_t)(0xA74); ctx->gpr[4] = _r; }'],
           ['{ uint64_t _a = ctx->gpr[4]; uint64_t _r = _a + (uint64_t)(int64_t)(0); ctx->gpr[4] = _r; } if (nhl_group_tab) ctx->gpr[4] = nhl_group_tab;   /* '
            '[NHL14-335] group table -> 64-entry copy */'])],
  'file': 'ppu_recomp_032.cpp'},
 {'func': 'func_000D336C',
  't32': False,
  'decls': ['extern "C" int nhl_more_leagues; extern "C" int nhl_pack_season_idx(int); extern "C" int nhl_pack_season_teams(int); extern "C" int '
            'nhl_pack_season_fill(int, uint32_t, uint32_t, uint32_t, uint32_t);   /* [NHL14-334] */'],
  'ops': [(1,
           [],
           ['if (nhl_more_leagues && (int32_t)ctx->gpr[4] >= 12 && (int32_t)ctx->gpr[4] <= 21) { ctx->gpr[3] = 0x84; if ((uint32_t)ctx->gpr[5]) '
            'vm_write32(ctx->gpr[5], (uint32_t)nhl_pack_season_teams((int32_t)ctx->gpr[4])); return; }   /* [NHL14-334] pack league: the WHL table is read '
            '(then replaced), its own team count */'])],
  'file': 'ppu_recomp_008.cpp'},
 {'func': 'func_000D38E8',
  't32': False,
  'decls': ['extern "C" int nhl_more_leagues; extern "C" int nhl_pack_season_idx(int); extern "C" int nhl_pack_season_teams(int); extern "C" int '
            'nhl_pack_season_fill(int, uint32_t, uint32_t, uint32_t, uint32_t);   /* [NHL14-334] */'],
  'ops': [(275, [], ['if ((int32_t)ctx->gpr[14] >= 12) ctx->gpr[24] = 11 << 4;   /* [NHL14-334] pack league: the WHL column map (all are 5,3,2,4) */']),
          (342,
           [],
           ['if ((int32_t)ctx->gpr[14] >= 12) { const int pn = nhl_pack_season_fill((int32_t)ctx->gpr[14], (uint32_t)ctx->gpr[15], (uint32_t)ctx->gpr[21], '
            '(uint32_t)ctx->gpr[17], (uint32_t)ctx->gpr[18]); if (pn >= 0) ctx->gpr[19] = (uint64_t)(int64_t)pn; }   /* [NHL14-334] pack league: its own '
            'schedule */'])],
  'file': 'ppu_recomp_008.cpp'},
 {'func': 'func_000D4008',
  't32': False,
  'decls': ['extern "C" int nhl_more_leagues; extern "C" int nhl_pack_season_idx(int); extern "C" int nhl_pack_season_teams(int); extern "C" int '
            'nhl_pack_season_fill(int, uint32_t, uint32_t, uint32_t, uint32_t);   /* [NHL14-334] */'],
  'ops': [(17,
           [],
           ['if (nhl_more_leagues) { const int pi = nhl_pack_season_idx((int32_t)ctx->gpr[4]); if (pi >= 0) { ctx->gpr[3] = (uint64_t)(int64_t)pi; goto '
            'loc_000D4110; } }   /* [NHL14-334] pack league -> season league 12+ */'])],
  'file': 'ppu_recomp_008.cpp'},
 {'func': 'func_0034BC6C',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(106,
           ['vm_write8(ctx->gpr[3] + 0x0, ctx->gpr[23]);'],
           ['vm_write8(ctx->gpr[3] + 0x0, ctx->gpr[23]); if (nhl_more_teams) vm_write8(ctx->gpr[3] + 0x3, nhl_tid_hi(ctx->gpr[23]));   /* [NHL14-333] 9-bit '
            'team id */']),
          (130, ['ctx->gpr[6] = vm_read8(ctx->gpr[6] + 0x0);'], ['ctx->gpr[6] = nhl_tid_8(ctx->gpr[6] + 0x0);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_028.cpp'},
 {'func': 'func_00117054',
  't32': False,
  'decls': ['extern "C" uint32_t nhl_group_tab;   /* [NHL14-335] nhl_groups.cpp */'],
  'ops': [(118,
           ['{ uint64_t _a = ctx->gpr[4]; uint64_t _r = _a + (uint64_t)(int64_t)(0xA74); ctx->gpr[4] = _r; }'],
           ['{ uint64_t _a = ctx->gpr[4]; uint64_t _r = _a + (uint64_t)(int64_t)(0); ctx->gpr[4] = _r; } if (nhl_group_tab) ctx->gpr[4] = nhl_group_tab;   /* '
            '[NHL14-335] group table -> 64-entry copy */'])],
  'file': 'ppu_recomp_010.cpp'},
 {'func': 'func_00952014',
  't32': False,
  'decls': ['#include "nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(174, ['ctx->gpr[4] = vm_read8(ctx->gpr[1] + 0x296);'], ['ctx->gpr[4] = nhl_tid_a(ctx->gpr[1] + 0x296);   /* [NHL14-333] 9-bit team id */'])],
  'file': 'ppu_recomp_079.cpp'},
 {'func': 'func_00305070',
  't32': True,
  'decls': ['#include "recompiled/nhl_tid.h"   /* [NHL14-333] */', 'extern "C" unsigned nhl_team_cap;   /* [NHL14-335] nhl_roster.cpp */'],
  'ops': [(329,
           [],
           ['if (nhl_more_teams && nhl_team_cap > 246) { const int32_t se = (int32_t)ctx->gpr[30] - (int32_t)(nhl_team_cap - 246); if (se >= 200 && se < 246 '
            '&& (int32_t)ctx->gpr[20] == se) ctx->gpr[20] = 246; }   /* [NHL14-335] pack slots 246+ after the inactive custom block (32-team copy) */']),
          (44,
           [],
           ['if (nhl_more_teams && (int32_t)ctx->gpr[20] >= 0x200) goto loc_00305340;   /* [NHL14-333] ids past the stock teams go through the per-id check '
            'below; hard stop at 512 */']),
          (48,
           ['if ((!((ctx->cr >> 31) & 1))) goto loc_0F0171F0;'],
           ['if ((!((ctx->cr >> 31) & 1)) && !(nhl_more_teams && (int32_t)ctx->gpr[20] < 0x200)) goto loc_0F0171F0;   /* [NHL14-333] keep checking ids past '
            'the stock teams */']),
          (193, ['ctx->gpr[23] = vm_read8(ctx->gpr[1] + 0x7A);'], ['ctx->gpr[23] = nhl_tid_a(ctx->gpr[1] + 0x7A);   /* [NHL14-333] 9-bit team id */']),
          (235,
           [],
           ['if (nhl_more_teams) { ctx->lr = 0x003051CC; func_00223F10(ctx); DRAIN_TRAMPOLINE(ctx); }   /* [NHL-401] in a career or season the ids here are season keys: only the cache knows them */ if (nhl_more_teams && (int32_t)ctx->gpr[3] == 0) {   /* [NHL14-333] the team cache is byte-keyed: build the team from the roster instead */',
            'ctx->gpr[3] = ctx->gpr[28] | 0x0; ctx->gpr[4] = ctx->gpr[20] | 0x0; ctx->gpr[5] = ctx->gpr[27] | 0x0;',
            'ctx->lr = 0x003051B0; func_00304308(ctx); DRAIN_TRAMPOLINE(ctx);',
            'ctx->gpr[26] = (int64_t)(int32_t)(1); goto loc_00305240;',
            '}']),
          (300,
           ['vm_write8(ctx->gpr[3] + 0x8, ctx->gpr[20]);'],
           ['vm_write8(ctx->gpr[3] + 0x8, ctx->gpr[20]); if (nhl_more_teams) vm_write8(ctx->gpr[3] + 0xB, nhl_tid_hi2(ctx->gpr[20], ctx->gpr[23]));   /* [NHL14-333] 9-bit '
            'team id */'])],
  'file': '../nhl_t32_funcs.cpp'},
 {'func': 'func_00227F84',
  't32': True,
  'decls': ['#include "recompiled/nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(37, ['ctx->gpr[3] = vm_read8(ctx->gpr[1] + 0x10C);'], ['ctx->gpr[3] = nhl_tid_8(ctx->gpr[1] + 0x10C);   /* [NHL14-333] 9-bit team id */'])],
  'file': '../nhl_t32_funcs.cpp'},
 {'func': 'func_0040BB60',
  't32': True,
  'decls': ['#include "recompiled/nhl_tid.h"   /* [NHL14-333] */'],
  'ops': [(216, ['ctx->gpr[6] = vm_read8(ctx->gpr[6] + 0x0);'], ['ctx->gpr[6] = nhl_tid_8(ctx->gpr[6] + 0x0);   /* [NHL14-333] 9-bit team id */']),
          (111,
           ['ctx->gpr[6] = vm_read8(ctx->gpr[5] + 0x88);'],
           ['ctx->gpr[6] = nhl_tid_8(ctx->gpr[5] + 0x88);   /* [NHL14-335] 9-bit team id (Season branch; 32-team copy) */']),
          (139,
           ['ctx->gpr[5] = vm_read8(ctx->gpr[5] + 0x88);'],
           ['ctx->gpr[5] = nhl_tid_8(ctx->gpr[5] + 0x88);   /* [NHL14-335] 9-bit team id (Season Select Team rows; 32-team copy) */'])],
  'file': '../nhl_t32_funcs.cpp'},
 {'func': 'func_00273C40',
  't32': True,
  'decls': ['extern "C" uint32_t nhl_season_league_fix(uint32_t);   /* [NHL14-335] nhl_t32.cpp */'],
  'ops': [(1053,
           ['ctx->gpr[4] = vm_read32(ctx->gpr[20] + 0x2AC);'],
           ['ctx->gpr[4] = nhl_season_league_fix(vm_read32(ctx->gpr[20] + 0x2AC));   /* [NHL14-335] pack league: the Season menu pick (32-team copy) */'])],
  'file': '../nhl_t32_funcs.cpp'},
 {'func': 'func_000D38E8',
  't32': True,
  'decls': ['extern "C" int nhl_more_leagues; extern "C" int nhl_pack_season_idx(int); extern "C" int nhl_pack_season_teams(int); extern "C" int '
            'nhl_pack_season_fill(int, uint32_t, uint32_t, uint32_t, uint32_t);   /* [NHL14-334] */'],
  'ops': [(274, [], ['if ((int32_t)ctx->gpr[14] >= 12) ctx->gpr[24] = 11 << 4;   /* [NHL14-334] pack league: the WHL column map (all are 5,3,2,4) */']),
          (346,
           [],
           ['if ((int32_t)ctx->gpr[14] >= 12) { const int pn = nhl_pack_season_fill((int32_t)ctx->gpr[14], (uint32_t)ctx->gpr[15], (uint32_t)ctx->gpr[21], '
            '(uint32_t)ctx->gpr[17], (uint32_t)ctx->gpr[18]); if (pn >= 0) ctx->gpr[19] = (uint64_t)(int64_t)pn; }   /* [NHL14-334] pack league: its own '
            'schedule */'])],
  'file': '../nhl_t32_funcs.cpp'},
 {'func': 'func_00165AF0',
  't32': False,
  'decls': ['extern "C" void nhl_ice_ads_league(ppu_context* ctx);   /* [NHL14-333c] nhl_hle.cpp */'],
  'ops': [(1, [], ["nhl_ice_ads_league(ctx);   /* [NHL14-333c] added leagues (r6 >= 22) take a stock league's ice ads */"])],
  'file': 'ppu_recomp_013.cpp'}]


def main():
    check = '--check' in sys.argv
    files = {}
    for h in HOOKS:
        files.setdefault(h['file'], []).append(h)
    total = 0
    for fname, hooks in files.items():
        p = os.path.normpath(os.path.join(REC, fname))
        data = open(p, 'rb').read()
        if MARK.search(data):
            print('%s: already hooked, left alone' % fname)
            continue
        nl = b'\r\n' if b'\r\n' in data[:4096] else b'\n'
        lines = data.decode('latin-1').split(nl.decode())
        heads = {}
        for i, l in enumerate(lines):
            m = re.match(r'^void (func_[0-9A-F]{8}(?:_t32)?)\(ppu_context\* ctx\) \{', l)
            if m:
                heads.setdefault(m.group(1), []).append(i)
        # bottom-up: earlier indices stay valid
        order = []
        for h in hooks:
            key = h['func'] + ('_t32' if h['t32'] else '')
            s = heads.get(key, [])
            if len(s) != 1:
                sys.exit('%s %s: %d definitions' % (fname, key, len(s)))
            order.append((s[0], h, key))
        order.sort(key=lambda x: -x[0])
        for s, h, key in order:
            e = s + 1
            while lines[e] != '}':
                e += 1
            fn = lines[s:e + 1]
            for i, old, new in sorted(h['ops'], key=lambda o: -o[0]):
                if old:
                    have = [x.strip() for x in fn[i:i + len(old)]]
                    if have != old:
                        sys.exit('%s %s @%d: expected %r, found %r' % (fname, key, i, old, have))
                    fn[i:i + len(old)] = ['        ' + x for x in new]
                else:
                    fn[i:i] = ['        ' + x for x in new]
            if 'wrap' in h:
                fn[0] = 'static void %s_game(ppu_context* ctx) {' % h['func']
                fn = ['static void %s_game(ppu_context* ctx);' % h['func']] + list(h['wrap']) + fn
            lines[s:e + 1] = fn
            total += len(h['ops']) + ('wrap' in h)
        # declarations: once each, above the first hooked function of the file
        first = min(i for i, l in enumerate(lines) if any(
            l.startswith(('void %s%s(ppu_context* ctx) {' % (h['func'], '_t32' if h['t32'] else ''),
                          'static void %s_game(ppu_context* ctx);' % h['func'])) for h in hooks))
        decls = []
        for h in hooks:
            for d in h['decls']:
                if d not in decls and d not in lines[:first]:
                    decls.append(d)
        lines[first:first] = decls
        print('%s: %d function(s), %d declaration(s)%s' % (fname, len(hooks), len(decls), ' (check only)' if check else ''))
        if not check:
            open(p, 'wb').write(nl.join(x.encode('latin-1') for x in lines))
    print('%d edit(s)' % total)


if __name__ == '__main__':
    main()
