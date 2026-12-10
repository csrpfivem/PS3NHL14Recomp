/* [NHL 14] Link stubs for lifted functions the hand-written port code names at NHL 15 addresses.
 * None left: nhl_groups.cpp and nhl_hle.cpp name NHL 14's twins since the team-packs port
 * (tools/nhl14_league_hooks.py). Kept as the place for the next such stub: one that runs says
 * so and stops instead of running a wrong NHL 14 function. */

#include <cstdio>
#include <cstdlib>

struct ppu_context;

[[maybe_unused]] [[noreturn]] static void nhl14_unported(const char* name, const char* where)
{
    std::fprintf(stderr, "[NHL14] %s (%s) is an NHL 15 address with no NHL 14 twin yet: a hook ran that "
                         "should not exist in NHL 14\n", name, where);
    std::fflush(stderr);
    std::abort();
}

#define NHL14_STUB(fn, where) void fn(ppu_context*) { nhl14_unported(#fn, where); }
