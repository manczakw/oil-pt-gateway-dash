#include "core.h"
#include "measure.h"
#include "screen.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

typedef uint8_t Frame[1024];
static Frame edge, badge;
static uint8_t ones[256];

static unsigned lit(const uint8_t *bytes)
{
    unsigned total = 0;
    for (unsigned i = 0; i < sizeof(Frame); ++i)
        total += ones[bytes[i]];
    return total;
}

static void check_digits(void)
{
    /* CRC32 of all large_draw(v, v) frames from v0.8.0 with
     * the 126 divider pixels cleared. Includes 10.0,
     * signed and three-digit temperatures, the decimal point and dashes. */
    uint32_t crc = UINT32_MAX;
    for (int v = -41; v <= 151; ++v) {
        Frame pixels;
        screen_draw(pixels, v, v);
        for (unsigned i = 0; i < sizeof pixels; ++i) {
            crc ^= pixels[i];
            for (unsigned bit = 0; bit < 8; ++bit)
                crc = (crc >> 1) ^ (crc & 1 ? 0xedb88320u : 0u);
        }
    }
    assert(~crc == 0xc94100edu);
}

/* Define the allowed pulse geometry independently in pixel coordinates. */
static void masks(void)
{
    for (int y = 0; y < 64; ++y) {
        for (int x = 0; x < 128; ++x) {
            int i = y / 8 * 128 + x;
            unsigned bit = 1u << (y % 8);
            if (x < 2 || x >= 126 || y >= 61 ||
                (y < 2 && (x <= 25 || x >= 108)))
                edge[i] |= bit;
            int inset = y % 32 - 3;
            if (inset > 7) inset = 15 - inset;
            if (inset > 2) inset = 2;
            if (inset >= 0 && x >= 31 - inset && x <= 58 + inset)
                badge[i] |= bit;
        }
    }
}

static void check_modes(void)
{
    Frame plain, steady, normal, full;
    unsigned least = 8192, peak = 0, peak_frame = 0, peak_full = 0;

    /* Allow either badge state on every numeric value, including recovery.
     * Each row has one further state, ERR with dashes. Check all 203 × 383
     * combinations, including pulses requested without an active badge. */
    for (int p = 0; p <= 202; ++p) {
        enum ScreenAlert a = p == 202 ? SCREEN_FAULT : p % 2 ? SCREEN_LOW : SCREEN_NONE;
        for (int t = 0; t <= 382; ++t) {
            enum ScreenAlert b = t == 382 ? SCREEN_FAULT : t % 2 ? SCREEN_HOT : SCREEN_NONE;
            screen_draw(plain, a == SCREEN_FAULT ? INVALID_PRESSURE : p / 2,
                        b == SCREEN_FAULT ? INVALID_TEMPERATURE : t / 2 - 40);
            memcpy(steady, plain, sizeof plain);
            screen_edges(steady, a, b, false);
            memcpy(full, plain, sizeof plain);
            screen_alerts(full, a, b, false);
            assert(memcmp(steady, full, sizeof steady) == 0);

            memcpy(normal, plain, sizeof plain);
            screen_edges(normal, a, b, true);
            memcpy(full, plain, sizeof plain);
            screen_alerts(full, a, b, true);
            if (!a && !b) {
                assert(memcmp(steady, plain, sizeof plain) == 0);
                assert(memcmp(normal, plain, sizeof plain) == 0);
                assert(memcmp(full, plain, sizeof plain) == 0);
                continue;
            }

            for (unsigned i = 0; i < sizeof steady; ++i) {
                unsigned flip = (i < 512 ? a : b) ? badge[i] : 0;
                assert(normal[i] == ((steady[i] ^ flip) | edge[i]));
                assert((steady[i] ^ full[i]) == 255);
            }
            unsigned s = lit(steady), n = lit(normal), f = lit(full);
            if (s < least) least = s;
            if (s > peak) peak = s;
            if (n > peak_frame) peak_frame = n;
            if (f > peak_full) peak_full = f;
        }
    }
    assert(least == 1109 && peak_full == 8192 - least);
    assert(peak == 2438 && peak_frame == 3204);
    printf("Active badge, lit pixels: steady %u..%u, edge max %u, full max %u\n",
           least, peak, peak_frame, peak_full);
}

static void waveform(int p, int t, int faults, enum ScreenAlert a, enum ScreenAlert b,
                     unsigned idle, unsigned framed, unsigned flashed)
{
    Frame steady, pulse, saved;
    screen_draw(steady, a == SCREEN_FAULT ? INVALID_PRESSURE : p / 10,
                b == SCREEN_FAULT ? INVALID_TEMPERATURE : t / 10);
    memcpy(pulse, steady, sizeof pulse);
    screen_edges(steady, a, b, false);
    screen_edges(pulse, a, b, true);
    assert(lit(steady) == idle && lit(pulse) == framed);

    sim_reset();
    assert(!lit(sim_edge_pixels()) && !lit(sim_pixels()));
    /* Start the cold fixture cold. A sudden 98 to 1 °C step would trip ERR. */
    int start = t < 980 ? t : 980;
    sim_step(340, start, 5000, 0);
    screen_draw(saved, 34, start / 10);
    assert(memcmp(saved, sim_edge_pixels(), sizeof saved) == 0);
    assert(memcmp(saved, sim_pixels(), sizeof saved) == 0);
    for (unsigned ms = 0; ms <= 5000; ms += sim_scan_ms()) {
        sim_step(p, t, 5000, faults);
        bool on = (a || b) && ms % 500 < 240;
        assert(sim_inverted() == on);
        memcpy(saved, sim_edge_pixels(), sizeof saved);
        assert(memcmp(saved, on ? pulse : steady, sizeof saved) == 0);
        const uint8_t *full = sim_pixels();
        assert(lit(full) == (on ? flashed : idle));
        for (unsigned i = 0; i < sizeof steady; ++i)
            assert((steady[i] ^ full[i]) == (on ? 255 : 0));
        assert(memcmp(saved, sim_edge_pixels(), sizeof saved) == 0);
    }
    printf("Inputs %d cbar, %d deci-C, faults %d: %u steady, %u edge, %u full\n",
           p, t, faults, idle, framed, flashed);
}

int main(void)
{
    for (unsigned i = 1; i < 256; ++i)
        ones[i] = ones[i >> 1] + (i & 1);
    check_digits();
    masks();
    check_modes();
    waveform(340, 980, 0, SCREEN_NONE, SCREEN_NONE, 1566, 1566, 1566);
    waveform(110, 1200, 0, SCREEN_LOW, SCREEN_HOT, 1976, 2742, 6216);
    waveform(340, 980, 4, SCREEN_FAULT, SCREEN_FAULT, 1312, 2000, 6880);
    waveform(110, 980, 0, SCREEN_LOW, SCREEN_NONE, 1644, 2390, 6548);
    waveform(340, 1200, 0, SCREEN_NONE, SCREEN_HOT, 1898, 2630, 6294);
    waveform(340, 980, 1, SCREEN_FAULT, SCREEN_NONE, 1468, 2168, 6724);
    waveform(340, 980, 2, SCREEN_NONE, SCREEN_FAULT, 1410, 2110, 6782);
    waveform(340, 1200, 1, SCREEN_FAULT, SCREEN_HOT, 1800, 2520, 6392);
    waveform(110, 980, 2, SCREEN_LOW, SCREEN_FAULT, 1488, 2222, 6704);
    waveform(340, 10, 1, SCREEN_FAULT, SCREEN_NONE, 1109, 1809, 7083);
    puts("Large layout and pulse checks passed");
    return 0;
}
