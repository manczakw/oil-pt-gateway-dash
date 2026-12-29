#include "screen.h"

#include <assert.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>

static uint8_t frame[1024];

static unsigned pixel(unsigned x, unsigned y)
{
    return ((unsigned)frame[128 * (y / 8) + x] >> (y % 8)) & 1u;
}

static uint32_t frame_crc(void)
{
    uint32_t crc = UINT32_MAX;
    for (unsigned i = 0; i < sizeof frame; ++i) {
        crc ^= frame[i];
        for (unsigned bit = 0; bit < 8; ++bit)
            crc = (crc >> 1) ^ ((crc & 1) ? 0xedb88320u : 0u);
    }
    return ~crc;
}

static void check_width(unsigned y, unsigned width)
{
    for (unsigned i = 0; i < 120; ++i) {
        assert(pixel(4 + i, y) == (i < width));
        assert(pixel(4 + i, y + 1) == (i < width));
    }
}

static void check_dashes(unsigned y)
{
    for (unsigned row = 0; row < 14; ++row)
        for (unsigned x = 64; x <= 102; ++x)
            assert(pixel(x, y + row) == ((row == 6 || row == 7) &&
                   ((x >= 81 && x <= 90) || x >= 93)));
}

static unsigned lit_pixels(unsigned first_y, unsigned height)
{
    unsigned lit = 0;
    for (unsigned y = first_y; y < first_y + height; ++y)
        for (unsigned x = 0; x < 128; ++x)
            lit += pixel(x, y);
    return lit;
}

static void check_alerts(void)
{
    uint8_t plain[1024];
    screen_draw(plain, 100, -40); /* widest pressure and signed temperature */
    for (enum ScreenAlert p = SCREEN_NONE; p <= SCREEN_FAULT; ++p) {
        for (enum ScreenAlert t = SCREEN_NONE; t <= SCREEN_FAULT; ++t) {
            for (unsigned phase = 0; phase < 2; ++phase) {
                memcpy(frame, plain, sizeof frame);
                screen_edges(frame, p, t, phase != 0);
                for (unsigned y = 0; y < 64; ++y) {
                    for (unsigned x = 0; x < 128; ++x) {
                        if (phase && (p || t) &&
                            (x < 2 || x >= 126 || y >= 61 ||
                             (y < 2 && (x < 26 || x >= 108)))) {
                            assert(pixel(x, y));
                            continue;
                        }
                        enum ScreenAlert alert = y < 32 ? p : t;
                        if (alert != SCREEN_NONE && x >= 29 && x <= 60 &&
                            y % 32 >= 3 && y % 32 <= 18)
                            continue;
                        unsigned byte = plain[128 * (y / 8) + x];
                        assert(pixel(x, y) == ((byte >> (y % 8)) & 1u));
                    }
                }
            }
        }
    }

    /* Visual reference frames for LOW + HOT and two ERR badges. */
    screen_draw(frame, 11, 138);
    screen_edges(frame, SCREEN_LOW, SCREEN_HOT, false);
    assert(frame_crc() == 0xb727dd28u);
    screen_draw(frame, 11, 138);
    screen_edges(frame, SCREEN_LOW, SCREEN_HOT, true);
    assert(frame_crc() == 0x5a46c0e8u);
    screen_draw(frame, -1, -41);
    screen_edges(frame, SCREEN_FAULT, SCREEN_FAULT, true);
    assert(frame_crc() == 0x22987e11u);
    check_dashes(4);
    check_dashes(36);

    /* The two rows occupy disjoint pages. Maximize each independently
     * over every reading, an invalid value, every label and both phases.
     * Even nonsensical combinations such as LOW at 10.0 bar are included. */
    unsigned peak_pressure = 0, peak_temperature = 0;
    for (enum ScreenAlert a = SCREEN_NONE; a <= SCREEN_FAULT; ++a) {
        for (unsigned phase = 0; phase < 2; ++phase) {
            for (int i = -41; i <= 150; ++i) {
                screen_draw(frame, i, i);
                screen_edges(frame, a, a, phase != 0);
                unsigned p = lit_pixels(0, 32);
                unsigned t = lit_pixels(32, 32);
                if (p > peak_pressure)
                    peak_pressure = p;
                if (t > peak_temperature)
                    peak_temperature = t;
            }
        }
    }
    unsigned peak = peak_pressure + peak_temperature;
    assert(peak == 3211);
    assert(peak * 100 < 40 * 128 * 64);
}

int main(void)
{
    /* Reviewed 20-pixel layout in CH1116 page order. */
    memset(frame, 0xff, sizeof frame);
    screen_draw(frame, 34, 98);
    assert(frame_crc() == 0xde2f5a60u);
    screen_draw(frame, 0, 0);
    assert(frame_crc() == 0x68659ac5u);
    screen_draw(frame, 99, 150);
    assert(frame_crc() == 0xe10dc5a1u);

    for (int p = 0; p <= 100; ++p) {
        screen_draw(frame, p, 98);
        assert(lit_pixels(29, 4) == 0); /* unbroken gap between rows */
        check_width(25, p < 60 ? 2u * (unsigned)p : 120u);
        assert(pixel(90, 18));             /* decimal point */
        assert(pixel(68, 1) == (p == 100)); /* leading 1 of 10.0 */
    }
    for (int t = -40; t <= 150; ++t) {
        screen_draw(frame, 50, t);
        check_width(57, t > 20 ? (unsigned)((t - 20) * 12 + 6) / 13 : 0u);
        if (t < 0) {
            unsigned x = t > -10 ? 82 : 68;
            for (unsigned i = 0; i < 10; ++i)
                assert(pixel(x + i, 42) && pixel(x + i, 43) && pixel(x + i, 44));
        }
    }

    uint8_t valid[1024];
    screen_draw(valid, 34, 98);
    screen_draw(frame, -1, 98);
    check_dashes(4);
    check_width(25, 0);
    assert(memcmp(frame + 512, valid + 512, 512) == 0);
    screen_draw(frame, 34, 151);
    check_dashes(36);
    check_width(57, 0);
    assert(memcmp(frame, valid, 512) == 0);
    screen_draw(frame, 101, -41);
    check_dashes(4);
    check_dashes(36);
    screen_draw(frame, INT_MIN, INT_MAX);
    check_dashes(4);
    check_dashes(36);

    check_alerts();
    screen_corners(frame);
    assert(pixel(0, 0) && pixel(0, 63) && pixel(127, 0) && pixel(127, 63));
    assert(pixel(8, 0) && !pixel(0, 8) && !pixel(8, 63) && !pixel(119, 0));
    assert(lit_pixels(0, 64) == 40);
    puts("Screen tests passed");
    return 0;
}
