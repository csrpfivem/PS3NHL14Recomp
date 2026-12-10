// [NHL 14] Which game this launcher installs and starts (made from the NHL 15 launcher).
// [NHL 15] Which game this launcher installs and starts. The launcher came from the NHL
// Legacy port; everything that names or checks the game is here or in installer.h
// (kTitleId) / installer.cpp (hashes).
#pragma once

constexpr const char* kGameName = "NHL 14";                    // UI text, settings header
constexpr const char* kGameNumber = "14";                      // [NHL 14] the big title on the PLAY page (was "15")
constexpr const wchar_t* kGameNameW = L"NHL 14";               // window title
constexpr const char* kGameDisc = "NHL 14";                    // "Your own <disc> disc"
constexpr const char* kGameExe = "NHL14.exe";                  // the recompiled game, beside the launcher
constexpr const wchar_t* kGameExeW = L"NHL14.exe";
constexpr const char* kSettingsHeader = "; NHL 14 native settings. Written by NHLLauncher; hand edits are kept.";

// Legacy's own text and roster handling (mod / roster wording, the Legacy roster save title);
// every Legacy-only feature has its own switch below.
constexpr bool kLegacyExtras = false;
// [NHL15-359] "Fast player geometry" (NHL_EDGE_NATIVE) and "No crowd" (NHL_NO_CROWD) on NHL 15's
// hooks (tools/nhl15_hooks.py EDGE on SPU program 01E04D80, NOCROWD on func_01597FEC / func_01492550).
// [NHL 14] On (12-07): EDGE on prog 01E36000, NOCROWD cull on func_01592F34 (run sp_edge_nocrowd:
// players right, empty stands, audio on). The launcher's no_crowd=2 acts as 1 here (no anim twin).
constexpr bool kSpeedOptions = true;
// [NHL15-359] "Ice light on players" (NHL_ICE_BOUNCE=0): a renderer switch (rsx_d3d12_backend.c #298),
// not tied to Legacy code.
constexpr bool kIceLight = true;
// [NHL15-358] VP6 movie bridge: the installer carves the movies into data\movies and the
// settings point [paths] movies there. The game hook is NHL 15's func_00DA5DF0 (Legacy's
// func_00D79E90, same code), tools/nhl15_hooks.py VP6BRIDGE.
// [NHL 14] On (12-07): VP6BRIDGE on func_00DB4BB8; same archive names and EB tables as NHL 15.
constexpr bool kMovies = true;
// [NHL15-356] Your music (Custom Audio: goal horns, goal songs, menu music...): the Mods page's
// YOUR MUSIC and AUDIO PACKS sections, the pack import at PLAY / on drop, and the Graphics page's
// "Your music volume". The game side (nhl_usermusic.cpp, cellSearch + cellMusicDecode2) is
// Legacy's as is; NHL 15's profile save (BLUS314360000) has the same Custom Audio section
// (id 5, 0x10428 bytes, same offset) that audio_pack.cpp rewrites.
// [NHL 14] On (12-07): NHL 14 runs the same UserMusicFramework (cellSearch + cellMusicDecode2;
// the library scan and the game's list searches seen in runs um1 / am3_fix) and its profile save
// BLUS311790000 has the Custom Audio section 5 at 0x10428 bytes, as NHL 15 / Legacy.
// Not yet confirmed by ear in game (needs a Custom Audio pick: goal horn / song / menu music).
constexpr bool kUserMusic = true;
// [NHL15-357] EA Trax (#318): your songs in Customize EA Sports Trax. NHL 15's bank has a shorter
// MBX header (records at 0x94, not 0xAC), 22 Trax songs and 14 empty MenuTunes records (49..62);
// trax.cpp now reads those from the files. Audio (EALayer3 44.1 kHz SNR), the SBR index, the
// GRF music lists and the cover templates (512 / 64 DXT5, 275x271 / 61x60 shown) match Legacy.
// [NHL 14] On (12-07): NHL 14's bank passes trax.cpp's checks offline (MBX header 0x8C like NHL 15,
// 231 sounds, 13 empty MenuTunes records from 71, 13 game songs); the game opens loose
// USRDIR/audio/music/music_samples.sbs/.sbr/musicboxdata/graffitidata first; cover templates
// e0.big / e0_thumb.big are 512 / 64 DXT5 with NHL 15's shapes. Not yet seen in game.
constexpr bool kTrax = true;
// Mods' rosters (#257): "Use its roster" on the Mods page. On NHL 15 a mod's Legacy roster is
// rebuilt as NHL 15's when it is placed (legacy_roster.cpp); an NHL 15 roster goes in as is.
// [NHL 14] On (12-07): NHL 14 has NHL 15's team slots and league ids, so the converter keeps its
// maps; it writes NHL 14's layout (nhl14_roster_layout.h) and fits NHL 14's narrower fields (audio
// ids, centre ice, variants, player art) and smaller tables (182 arenas, 194 team colours). An NHL 15
// roster is converted too (ids 1:1); an NHL 14 one goes in as is. Tested: 26-27Extras (Legacy) ->
// loaded from Customize > Load > Rosters, live match with its players and gear.
constexpr bool kRosters = true;
constexpr const char* kSaveTitle = "NHL\xC2\xAE 14";   // the TITLE of the game's own saves (PARAM.SFO)
// [NHL 15] Game Patch page shown as is. On NHL 15 skip intro, more jersey slots (room table
// 0x01B18388) and stock team names (custom teams from 216) work. 32 teams is ported (patch list
// nhl/t32/t32_patch_nhl15.json from tools/nhl15_t32_patch.py; All-Stars in slots 209 / 210).
// More leagues is ported for Play Now (tools/nhl15_more_leagues_hooks.py; NHL 15's league tables in
// nhl_t32.cpp); its Season league types and team packs stay Legacy only.
// [NHL 14] All rows ported 12-07: skip intro (incl. match audio), more jersey slots (room table
// 0x01B015E0, {123, 764}), 32 teams (nhl/t32/t32_patch_nhl14.json from tools/nhl14_t32_patch.py;
// years shifted 2: NHL 14 is the 2013-14 season), stock names, more leagues + team packs
// (tools/nhl14_more_leagues_hooks.py, tools/nhl14_league_hooks.py). Tested in Play Now with and
// without 32 teams (KHL pack teams, logos from the mod, a live match).
constexpr bool kPatchPage = true;
constexpr bool kPatchTeams = true;
