// In the place of ota/wasm3.c, for a development build of an app without updates. Such a build keeps code that nobody calls, and so the linker asks for this door.
#include <stdint.h>

uint64_t bone_ota_door(uint64_t what, uint64_t box, const uint8_t *in, uint64_t n) {
    (void)what; (void)box; (void)in; (void)n;
    return 0;
}
