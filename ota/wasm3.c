// The interpreter for updates. This is the only file that knows wasm3 (MIT license, see tools/ota/fetch.py), and all that Blood knows of it is
// `bone_ota_door`, see bone/ota_engine.blood. Another interpreter takes its place by answering the same wishes.
// It is compiled into an app only when the app takes updates (HAS_OTA): then tools/names.py names it in
// workspace.blood.
//
// A module has no imports: it can calculate and nothing else. Its memory, its depth and its time have limits, and whatever goes wrong in it is
// an answer of 0 here, never the end of the app.

// No signal handlers: the phone and other libraries have their own. Memory is checked at each access instead.
#define d_m3GuardedMemory 0
// And nothing else of the system. So it cannot ask how large the stack is, and gets a part that fits into the 1 MB of an iPhone's main thread.
#define d_m3HasPosixHost 0
#define d_m3HasWin32Host 0
#define d_m3MaxNativeStack (384 * 1024)
#define d_m3HasAtomics 0
#define d_m3HasExceptionHandling 0
#define d_m3HasTypedRefs 0
#define d_m3HasStackSwitching 0
#define d_m3HasSnapshots 0
#define d_m3HasMemory64 0
#define d_m3HasMultiMemory 0
#define d_m3HasWideArithmetic 0
#define d_m3HasCompactImports 0
#define d_m3VerboseErrorMessages 0
#define M3_IMPLEMENT_ERROR_STRINGS
#include "m3_bind.c"
#include "m3_code.c"
#include "m3_compile.c"
#include "m3_core.c"
#include "m3_deterministic.c"
#include "m3_env.c"
#include "m3_function.c"
#include "m3_info.c"
#include "m3_module.c"
#include "m3_parse.c"
#include "m3_validate.c"
#include <stdio.h>
#include <string.h>

#define MOST_FILE (32u << 20)
#define MOST_MEMORY (128ull << 20)
#define MOST_WORDS (8u << 20)
#define STACK (512u << 10)
// One gas unit is a ten-thousandth of a gas, and a plain instruction costs a hundredth of a gas. So this is about 300 million instructions for one
// step, a third of a second on a computer. A screen with 300 rows takes 4 million. Android ends an app that is busy for five seconds.
#define MOST_WORK (300000000ull * 100)

typedef struct { uint8_t *file; IM3Environment env; IM3Runtime run; IM3Module module; IM3Function room, give, call, take; uint64_t app, work; uint32_t *answer; } Box;
static const char *why = "";

static void leave(Box *b) {
    if (b->run) m3_FreeRuntime(b->run);
    else if (b->module) m3_FreeModule(b->module);
    if (b->env) m3_FreeEnvironment(b->env);
    free(b->answer);
    free(b->file);
    free(b);
}

static M3Result work(Box *b) { return m3_SetResourceLimit(b->run, c_m3Limit_GasUnits, b->work); }

static M3Result begin(Box *b, uint32_t size) {
    M3Result r;
    if (!(b->env = m3_NewEnvironment())) return "no memory";
    if ((r = m3_ParseModule(b->env, &b->module, b->file, size))) return r;
    if (b->module->numFuncImports) return "the module wants something from outside";
    if (!(b->run = m3_NewRuntime(b->env, STACK, NULL))) return "no memory";
    if ((r = m3_SetResourceLimit(b->run, c_m3Limit_MemoryBytes, MOST_MEMORY))) return r;
    if ((r = work(b))) return r;
    if ((r = m3_LoadModule(b->run, b->module))) return r;
    IM3Function f;
    if (!m3_FindFunction(&f, b->run, "__wasm_call_ctors") && (r = m3_CallV(f))) return r;
    if ((r = m3_FindFunction(&b->room, b->run, "blood_alloc"))) return r;
    if ((r = m3_FindFunction(&b->give, b->run, "blood_free"))) return r;
    if ((r = m3_FindFunction(&b->call, b->run, "bone_ota_call"))) return r;
    if ((r = m3_FindFunction(&b->take, b->run, "bone_ota_take"))) return r;
    if ((r = m3_FindFunction(&f, b->run, "bone_ota_open"))) return r;
    if (m3_GetArgCount(f) != 0 || m3_GetRetCount(f) != 1 || m3_GetRetType(f, 0) != c_m3Type_i64) return "bone_ota_open has another form";
    if (m3_GetArgCount(b->call) != 3 || m3_GetRetCount(b->call) != 1 || m3_GetRetType(b->call, 0) != c_m3Type_i32) return "bone_ota_call has another form";
    if (m3_GetArgCount(b->take) != 3 || m3_GetRetCount(b->take) != 0) return "bone_ota_take has another form";
    if (m3_GetArgCount(b->room) != 2 || m3_GetRetCount(b->room) != 1 || m3_GetArgCount(b->give) != 2) return "the module was made by another Blood";
    if ((r = m3_CallV(f))) return r;
    return m3_GetResultsV(f, &b->app);
}

// The module comes as bytes: for Bone Player, which writes nobody's code to the phone. See bone/ota_play.blood.
static uint64_t open_bytes(const uint8_t *in, uint64_t size) {
    if (!size || size > MOST_FILE) { why = "cannot read the module"; return 0; }
    Box *b = calloc(1, sizeof(Box));
    if (!b) { why = "no memory"; return 0; }
    b->work = MOST_WORK;
    b->file = malloc((size_t)size);
    if (b->file) memcpy(b->file, in, (size_t)size);
    M3Result r = b->file ? begin(b, (uint32_t)size) : "no memory";
    if (r) { why = r; leave(b); return 0; }
    return (uint64_t)(uintptr_t)b;
}

static uint64_t open_box(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) { why = "cannot open the file"; return 0; }
    Box *b = calloc(1, sizeof(Box));
    long size = -1;
    if (b && !fseek(f, 0, SEEK_END)) size = ftell(f);
    if (size > 0 && size <= (long)MOST_FILE && !fseek(f, 0, SEEK_SET)) {
        b->file = malloc((size_t)size);
        if (b->file && fread(b->file, 1, (size_t)size, f) != (size_t)size) size = 0;
    }
    fclose(f);
    if (!b) { why = "no memory"; return 0; }
    b->work = MOST_WORK;
    M3Result r = size > 0 && b->file ? begin(b, (uint32_t)size) : "cannot read the file";
    if (r) { why = r; leave(b); return 0; }
    return (uint64_t)(uintptr_t)b;
}

// Room in the module's memory, and where it is out here.
static M3Result room(Box *b, uint32_t n, uint32_t *at, uint8_t **here) {
    M3Result r;
    size_t size = 0;
    if ((r = m3_CallV(b->room, n, 16u))) return r;
    if ((r = m3_GetResultsV(b->room, at))) return r;
    uint8_t *mem = m3_GetMemory(b->module, &size, 0);
    if (!mem || !*at || (uint64_t)*at + n > size) return "the module has no room";
    *here = mem + *at;
    return NULL;
}

// The answer stays where it is until the next wish: the number of words, itself among them, and the others.
static M3Result call_box(Box *b, const void *in, uint32_t len, uint64_t *out) {
    M3Result r;
    uint32_t at = 0, words = 0, n = len ? len : 1;
    uint8_t *here;
    if ((r = work(b))) return r;
    if ((r = room(b, n, &at, &here))) return r;
    memcpy(here, in, len);
    if ((r = m3_CallV(b->call, b->app, at, len))) return r;
    if ((r = m3_GetResultsV(b->call, &words))) return r;
    if ((r = m3_CallV(b->give, at, n))) return r;
    if (words < 1 || words > MOST_WORDS) return "the answer is too long";
    if ((r = room(b, words * 4, &at, &here))) return r;
    if ((r = m3_CallV(b->take, b->app, at, words))) return r;
    size_t size = 0;
    // The memory may have grown and lie somewhere else.
    here = m3_GetMemory(b->module, &size, 0);
    if (!here || (uint64_t)at + (uint64_t)words * 4 > size) return "the answer lies outside";
    uint32_t *mine = realloc(b->answer, (size_t)words * 4);
    if (!mine) return "no memory";
    b->answer = mine;
    memcpy(mine, here + at, (size_t)words * 4);
    if ((r = m3_CallV(b->give, at, words * 4))) return r;
    mine[0] = words;
    *out = (uint64_t)(uintptr_t)mine;
    return NULL;
}

// The wishes: 1 opens the file whose path is at `in` and gives its number, 2 hands the module `box` the `n` bytes at `in` and gives the address of
// the answer, 3 closes it, 4 gives the address of the reason why the last wish failed, and for tests: 5 lets one step
// do only `n` units of work, 6 gives about how many instructions the last one took. 7 is like 1 for a module whose `n` bytes are at `in`.
uint64_t bone_ota_door(uint64_t what, uint64_t box, const uint8_t *in, uint64_t n) {
    Box *b = (Box *)(uintptr_t)box;
    uint64_t out = 0;
    if (what == 1) return open_box((const char *)in);
    if (what == 7) return open_bytes(in, n);
    if (what == 2) {
        M3Result r = n > 0xFFFFFFFFu ? "too long" : call_box(b, in, (uint32_t)n, &out);
        if (r) { why = r; return 0; }
    }
    if (what == 3) leave(b);
    if (what == 4) return (uint64_t)(uintptr_t)why;
    if (what == 5) b->work = n;
    if (what == 6) return m3_GetResourceUsage(b->run, c_m3Limit_GasUnits) / 100;
    return out;
}
