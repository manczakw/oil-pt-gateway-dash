/* Deterministic host exercise of acquisition through the held dashboard frame.
 * The display fault here is a status input. Power and SPI are tested separately. */
#include "frame.h"

#include <assert.h>
#include <stdio.h>

enum { STARTS = 256, SCANS = 4096, BLOCK = 256, VREF_CAL = 1650 };
static unsigned flags, frames, wraps, gaps, low, hot, errors, hidden;

/* Fixed sequence across host C libraries. */
static uint32_t next_word(void)
{
    static uint32_t state = 0x03108000u;
    state ^= state << 13;
    state ^= state >> 17;
    state ^= state << 5;
    return state;
}

static void stimulus(Sample *s, Calibration *cal, uint32_t ms, unsigned phase)
{
    /* Healthy intervals allow recovery on both sides of each disturbance. */
    for (unsigned j = 0; j < BURST_ROUNDS; ++j) {
        uint32_t w = next_word();
        s[j] = (Sample){.ms = ms, .pressure = 1150 + w % 9, .ntc = 124 + (w >> 8) % 3,
                        .excitation = 2482, .vref = 1500, .input = 1624};
        if (phase > 64 && phase < 80) {
            /* Alternate sides of both warning thresholds. */
            s[j].pressure = 754 + w % 9;
            s[j].ntc = 81 + (w >> 8) % 4;
        } else if (phase >= 240) {
            /* Sample both sides of rail validity and sensor span checks. */
            static const uint16_t p[] = {0, 309, 310, 311, 2791, 2793, 2794, 4095};
            static const uint16_t t[] = {0, 36, 37, 38, 2807, 2809, 3102, 4095};
            static const uint16_t e[] = {2357, 2358, 2482, 2605, 2606};
            static const uint16_t ref[] = {1374, 1375, 1500, 1650, 1651};
            s[j].pressure = p[w % 8];
            s[j].ntc = t[(w >> 8) % 8];
            s[j].excitation = e[(w >> 16) % 5];
            s[j].vref = ref[(w >> 24) % 5];
        }
    }

    Sample *one = &s[next_word() % BURST_ROUNDS];
    if (phase == 64) {
        /* Exactly one pair crosses LOW and HOT. Neither mean should cross. */
        one->pressure = 757;
        one->ntc = 82;
    } else if (phase >= 144 && phase < 176) {
        switch (next_word() % 12) {
        case 0: one->ms -= MEASURE_MAX_AGE_MS + 1; break;
        case 1: one->vref = 0; break;
        case 2: one->sensor_fault = true; break;
        case 3: one->display_fault = true; break;
        case 4: one->excitation = 0; break;
        case 5: one->pressure = 4095; break;
        case 6: one->ntc = 0; break;
        case 7: one->input = 4095; break;
        case 8: cal->pressure_gain = 9799; break;
        case 9: one->pressure = 310; break;
        case 10: one->ntc = 49; break;
        case 11: one->ms -= MEASURE_MAX_AGE_MS; break;
        }
    }
}

static void check_decision(const Sample *s, const Calibration *cal, uint32_t ms,
                           const Burst *b, View previous, View v)
{
    /* Derive validity and warning entry from individual conversions, without
     * trusting the burst's extrema or the smoothed digits. */
    bool bad_p = false, bad_t = false, danger_p = false, danger_t = false;
    unsigned faults = 0;
    for (unsigned j = 0; j < BURST_ROUNDS; ++j) {
        Reading r = measure(&s[j], ms, VREF_CAL, cal);
        faults |= r.faults;
        bad_p |= r.pressure_cbar == INVALID_CBAR;
        bad_t |= r.temperature_decic == INVALID_DECIC;
        danger_p |= r.pressure_cbar <= LOW_CBAR;
        danger_t |= r.temperature_decic >= HOT_DECIC;
    }
    flags |= faults;
    assert(b->reading.faults == faults);
    assert((b->reading.pressure_cbar == INVALID_CBAR) == bad_p);
    assert((b->reading.temperature_decic == INVALID_DECIC) == bad_t);
    if (bad_p) assert(v.pressure == SCREEN_FAULT);
    if (bad_t) assert(v.temperature == SCREEN_FAULT);
    /* A repeated fault may hold ERR during recovery. Never show normal. */
    if (!bad_p && danger_p)
        assert(v.pressure == SCREEN_LOW ||
               (previous.pressure == SCREEN_FAULT && v.pressure == SCREEN_FAULT));
    if (!bad_t && danger_t)
        assert(v.temperature == SCREEN_HOT ||
               (previous.temperature == SCREEN_FAULT && v.temperature == SCREEN_FAULT));
    assert(v.pressure == SCREEN_FAULT ? v.bar_tenths == INVALID_PRESSURE :
           v.bar_tenths >= 0 && v.bar_tenths <= 100);
    assert(v.temperature == SCREEN_FAULT ? v.celsius == INVALID_TEMPERATURE :
           v.celsius >= -40 && v.celsius <= 150);
    assert(!v.inverted || v.pressure || v.temperature);
    low += v.pressure == SCREEN_LOW;
    hot += v.temperature == SCREEN_HOT;
    errors += v.pressure == SCREEN_FAULT || v.temperature == SCREEN_FAULT;
}

static void check_badge(const uint8_t *row, enum ScreenAlert alert, bool inverted)
{
    /* Middle eight rows at the outline and blank spacer before the text. */
    assert(row[128 + 29] == ((alert != SCREEN_NONE) != inverted ? 255 : 0));
    assert(row[128 + 35] == (inverted ? 255 : 0));
}

static void run(void)
{
    Monitor wrapped = {0}, linear = {0};
    View previous = {0};
    uint8_t pixels[1024] = {0};
    uint32_t time = 0, ms = 0u - (1 + next_word() % (SCANS - 1)) * SCAN_MS;
    uint32_t last_frame = ms - FRAME_MS;
    for (unsigned i = 0; i < SCANS; ++i) {
        unsigned phase = i % BLOCK;
        Sample s[BURST_ROUNDS];
        Calibration cal = NOMINAL_CALIBRATION;
        stimulus(s, &cal, ms, phase);
        Burst b = measure_burst(s, ms, VREF_CAL, &cal);
        View v = monitor_step(&wrapped, &b, ms);
        View ref = monitor_step(&linear, &b, time);
        assert(v.pressure == ref.pressure && v.temperature == ref.temperature);
        assert(v.bar_tenths == ref.bar_tenths && v.celsius == ref.celsius);
        assert(v.inverted == ref.inverted && v.urgent == ref.urgent &&
               v.temperature_step == ref.temperature_step);
        check_decision(s, &cal, ms, &b, previous, v);
        if (frame_due(&previous, &v, ms - last_frame)) {
            screen_draw(pixels, v.bar_tenths, v.celsius);
            screen_alerts(pixels, v.pressure, v.temperature, v.inverted);
            last_frame = ms;
            ++frames;
        }
        check_badge(pixels, v.pressure, v.inverted);
        check_badge(pixels + 512, v.temperature, v.inverted);
        assert(ms - last_frame < FRAME_MS && (!v.urgent || last_frame == ms));
        if (phase == 64) {
            assert(!previous.pressure && !previous.temperature);
            assert(b.reading.pressure_cbar > LOW_CBAR && b.reading.temperature_decic < HOT_DECIC);
            assert(last_frame == ms && v.pressure == SCREEN_LOW && v.temperature == SCREEN_HOT);
            assert(v.bar_tenths == 18 && v.celsius == 115);
            ++hidden;
        }
        previous = v;
        /* Reserve 64 uninterrupted scans for fault recovery and clearance. */
        unsigned dt = (phase >= 64 && phase < 240 && next_word() % 97 == 0 ? 3 : 1) * SCAN_MS;
        gaps += dt > SCAN_MS;
        wraps += ms + dt < ms;
        ms += dt;
        time += dt;
    }
}

int main(void)
{
    for (unsigned n = 0; n < STARTS; ++n)
        run();
    assert(wraps == STARTS && gaps && hidden == STARTS * SCANS / BLOCK);
    assert(flags == (FAULT_STALE | FAULT_REFERENCE | FAULT_SENSOR | FAULT_DISPLAY |
                     FAULT_EXCITATION | FAULT_PRESSURE | FAULT_NTC | FAULT_INPUT | FAULT_CALIBRATION));
    printf("Endurance: %u scans, %u starts, %u wraps, %u gaps, %u frames, "
           "%u LOW, %u HOT, %u ERR, %u dual crossings hidden by means\n",
           (unsigned)(STARTS * SCANS), (unsigned)STARTS, wraps, gaps, frames, low, hot, errors, hidden);
    return 0;
}
