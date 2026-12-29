#include "monitor.h"

#include <assert.h>
#include <stdio.h>

static View scan(Monitor *m, uint32_t ms, int p, int t)
{
    Reading r = {
        .pressure_cbar = p, .temperature_decic = t,
        .bar_tenths = p < 0 ? INVALID_PRESSURE : (p + 5) / 10,
        .celsius = t == INVALID_DECIC ? INVALID_TEMPERATURE : (t + (t < 0 ? -5 : 5)) / 10
    };
    Burst burst = { .reading = r, .pressure_min_cbar = p, .pressure_max_cbar = p,
                    .temperature_min_decic = t, .temperature_max_decic = t };
    return monitor_step(m, &burst, ms);
}

static void check_filters(void)
{
    Monitor m = {0};
    View v = scan(&m, 0, 340, 980);
    assert(v.bar_tenths == 34 && v.celsius == 98 && !v.inverted);
    assert(v.pressure == SCREEN_NONE && v.temperature == SCREEN_NONE);
    for (unsigned i = 1; i < 80; ++i) {
        /* Jitter around the half-digit should not toggle either digit. */
        int jitter = i % 2 ? 4 : 6;
        v = scan(&m, i * SCAN_MS, 340 + jitter, 980 + jitter);
        assert(v.bar_tenths == 34 && v.celsius == 98);
    }
    v = scan(&m, 1600, 500, 1080);
    assert(v.bar_tenths > 34 && v.bar_tenths < 50 && v.celsius < 102);
    for (unsigned i = 1; i <= 100; ++i)
        v = scan(&m, 1600 + i * SCAN_MS, 500, 1080);
    assert(v.bar_tenths == 50 && v.celsius == 108);
    v = scan(&m, 3620, 470, 1080);
    assert(v.bar_tenths == 47 && v.pressure == SCREEN_NONE);
    v = scan(&m, 3700, 1000, -400);
    assert(v.bar_tenths == 100 && v.celsius == -40);
    for (unsigned i = 1; i <= 100; ++i)
        v = scan(&m, 3700 + i * SCAN_MS, 1000, -300);
    assert(v.celsius == -30);
}

static void check_startup(void)
{
    Monitor m = {0};
    for (unsigned ms = 0; ms < 200; ms += SCAN_MS) {
        View v = scan(&m, ms, 0, 200);
        assert(v.pressure == SCREEN_LOW && !v.inverted && v.bar_tenths == 0);
    }
    for (unsigned ms = 200; ms < 700; ms += SCAN_MS)
        assert(scan(&m, ms, 200, 200).pressure == SCREEN_LOW);
    View v = scan(&m, 700, 200, 200);
    assert(v.pressure == SCREEN_NONE && v.bar_tenths == 20);
    v = scan(&m, 720, 180, 200);
    assert(v.pressure == SCREEN_LOW && v.inverted && v.bar_tenths == 18);

    m = (Monitor){0};
    v = scan(&m, 0, 200, 1150);
    assert(v.temperature == SCREEN_HOT && v.inverted && v.celsius == 115);
}

static void check_pulses(uint32_t start)
{
    Monitor m = {0};
    View v = scan(&m, start - SCAN_MS, 181, 1149);
    assert(v.pressure == SCREEN_NONE && v.temperature == SCREEN_NONE);
    for (unsigned dt = 0; dt < 60000; dt += SCAN_MS) {
        v = scan(&m, start + dt, dt ? 199 : 180, dt ? 1101 : 1150);
        assert(v.pressure == SCREEN_LOW && v.temperature == SCREEN_HOT);
        assert(v.inverted == (dt % 500 < 240));
    }
    /* A late scan starts just one new cycle. No rapid catch-up flashes. */
    assert(scan(&m, start + 61320, 150, 1250).inverted);
    assert(!scan(&m, start + 61560, 150, 1250).inverted);
    assert(!scan(&m, start + 61800, 150, 1250).inverted);
    assert(scan(&m, start + 61820, 150, 1250).inverted);
}

static void check_handoff(uint32_t start)
{
    Monitor m = {0};
    scan(&m, start - SCAN_MS, 340, 1120);
    for (unsigned dt = 0; dt <= 2600; dt += SCAN_MS) {
        /* HOT joins LOW during its dark phase, then continues by itself.
         * The last warning clears 100 ms into a bright phase. */
        View v = scan(&m, start + dt, dt < 1200 ? 120 : 340,
                      dt >= 300 && dt < 2100 ? 1150 : 1100);
        assert((v.pressure == SCREEN_LOW) == (dt < 1700));
        assert((v.temperature == SCREEN_HOT) == (dt >= 300 && dt < 2600));
        assert(v.inverted == (dt < 2600 && dt % 500 < 240));
    }
    /* Show the next ERR immediately without squeezing in an extra flash. */
    for (unsigned dt = 2620; dt <= 4000; dt += SCAN_MS) {
        View v = scan(&m, start + dt, INVALID_CBAR, 1100);
        assert(v.pressure == SCREEN_FAULT);
        assert(v.inverted == (dt >= 3000 && dt % 500 < 240));
    }

    /* An NTC fault at startup must pulse, then leave unarmed LOW steady. */
    m = (Monitor){0};
    for (unsigned dt = 0; dt <= 2500; dt += SCAN_MS) {
        View v = scan(&m, start + dt, 0, dt < 1200 ? INVALID_DECIC : 200);
        assert(v.pressure == SCREEN_LOW);
        assert((v.temperature == SCREEN_FAULT) == (dt < 1600));
        assert(v.inverted == (dt < 1600 && dt % 500 < 240));
    }
}

static void check_clear(uint32_t start)
{
    Monitor m = {0};
    scan(&m, start, 500, 1000);
    View v = scan(&m, start + 20, 120, 1150);
    assert(v.bar_tenths == 12 && v.celsius == 115 && v.inverted);
    for (unsigned dt = 40; dt <= 500; dt += SCAN_MS)
        scan(&m, start + dt, 200, 1100);
    /* Reset one timer with a value inside the hysteresis band. */
    scan(&m, start + 520, 199, 1100);
    v = scan(&m, start + 540, 200, 1100);
    assert(v.pressure == SCREEN_LOW && v.temperature == SCREEN_NONE);
    /* A missed scan resets the remaining timer. */
    for (unsigned dt = 580; dt < 1080; dt += SCAN_MS)
        assert(scan(&m, start + dt, 200, 1100).pressure == SCREEN_LOW);
    v = scan(&m, start + 1080, 200, 1100);
    assert(v.pressure == SCREEN_NONE && !v.inverted);
    v = scan(&m, start + 1100, 180, 1150);
    assert(v.pressure == SCREEN_LOW && v.temperature == SCREEN_HOT && !v.inverted);
    for (unsigned dt = 1120; dt <= 1620; dt += SCAN_MS)
        v = scan(&m, start + dt, 200, 1100);
    assert(v.pressure == SCREEN_NONE && v.temperature == SCREEN_NONE);
    assert(!scan(&m, start + 1640, 180, 1150).inverted);
    assert(scan(&m, start + 2020, 180, 1150).inverted);
}

static void check_faults(uint32_t start)
{
    Monitor m = {0};
    scan(&m, start, 350, 850);
    View v = scan(&m, start + 20, INVALID_CBAR, 850);
    assert(v.inverted && v.pressure == SCREEN_FAULT && v.bar_tenths == INVALID_PRESSURE);
    assert(v.temperature == SCREEN_NONE && v.celsius == 85);
    for (unsigned dt = 40; dt <= 220; dt += SCAN_MS)
        scan(&m, start + dt, 300, 850);
    /* A missed scan, then a second bad scan, both restart recovery. */
    for (unsigned dt = 260; dt <= 640; dt += SCAN_MS)
        assert(scan(&m, start + dt, 300, 850).pressure == SCREEN_FAULT);
    scan(&m, start + 660, INVALID_CBAR, 850);
    for (unsigned dt = 680; dt < 1080; dt += SCAN_MS)
        assert(scan(&m, start + dt, 300, 850).pressure == SCREEN_FAULT);
    v = scan(&m, start + 1080, 100, 1200);
    assert(v.pressure == SCREEN_LOW && v.bar_tenths == 10);
    assert(v.temperature == SCREEN_HOT && v.celsius == 120);
    v = scan(&m, start + 1100, 100, INVALID_DECIC);
    assert(v.pressure == SCREEN_LOW && v.temperature == SCREEN_FAULT);
    assert(v.celsius == INVALID_TEMPERATURE);
    v = scan(&m, start + 1120, INVALID_CBAR, INVALID_DECIC);
    assert(v.pressure == SCREEN_FAULT && v.temperature == SCREEN_FAULT);
    for (unsigned dt = 1140; dt <= 1540; dt += SCAN_MS)
        v = scan(&m, start + dt, 190, 1120);
    assert(v.pressure == SCREEN_LOW && v.temperature == SCREEN_HOT);
    assert(v.bar_tenths == 19 && v.celsius == 112);

    m = (Monitor){0};
    scan(&m, start, INVALID_CBAR, INVALID_DECIC);
    /* A valid warning is visible on the first good burst. On repeated
     * interruptions keep ERR steady instead of flickering at 25 Hz. */
    v = scan(&m, start + 20, 100, 1200);
    assert(v.pressure == SCREEN_LOW && v.temperature == SCREEN_HOT);
    assert(v.bar_tenths == 10 && v.celsius == 120);
    scan(&m, start + 40, INVALID_CBAR, INVALID_DECIC);
    for (unsigned dt = 60; dt <= 800; dt += 2 * SCAN_MS) {
        v = scan(&m, start + dt, 100, 1200);
        assert(v.pressure == SCREEN_FAULT && v.temperature == SCREEN_FAULT);
        v = scan(&m, start + dt + SCAN_MS, INVALID_CBAR, INVALID_DECIC);
        assert(v.pressure == SCREEN_FAULT && v.temperature == SCREEN_FAULT);
        assert(v.bar_tenths == INVALID_PRESSURE && v.celsius == INVALID_TEMPERATURE);
    }
    for (unsigned dt = 820; dt < 1220; dt += SCAN_MS)
        assert(scan(&m, start + dt, 100, 1200).pressure == SCREEN_FAULT);
    v = scan(&m, start + 1220, 100, 1200);
    assert(v.pressure == SCREEN_LOW && v.temperature == SCREEN_HOT);
}

static void check_steps(uint32_t start)
{
    Monitor m = {0};
    View v = scan(&m, start, 340, 1190);
    assert(!v.temperature_step && v.temperature == SCREEN_HOT);
    v = scan(&m, start + 20, 340, 1450);
    assert(v.temperature_step && v.urgent && v.celsius == 145);
    v = scan(&m, start + 40, 340, 1200);
    assert(v.temperature_step && v.temperature == SCREEN_HOT);
    v = scan(&m, start + 60, 120, 1050);
    assert(v.temperature_step && v.temperature == SCREEN_FAULT);
    assert(v.celsius == INVALID_TEMPERATURE && v.pressure == SCREEN_LOW);
    for (unsigned dt = 80; dt < 480; dt += SCAN_MS)
        assert(scan(&m, start + dt, 300, 1050).temperature == SCREEN_FAULT);
    v = scan(&m, start + 480, 300, 1050);
    assert(!v.temperature_step && v.temperature == SCREEN_HOT && v.celsius == 105);
    v = scan(&m, start + 500, 300, 950);
    assert(v.temperature_step && v.temperature == SCREEN_FAULT);
    v = scan(&m, start + 520, 300, 1250);
    assert(v.temperature == SCREEN_HOT && v.celsius == 125);
    v = scan(&m, start + 560, 300, 400);
    assert(!v.temperature_step && v.celsius == 40); /* time gap */
    scan(&m, start + 580, 300, INVALID_DECIC);
    v = scan(&m, start + 600, 300, -300);
    assert(!v.temperature_step && v.temperature == SCREEN_FAULT);
}

static void check_extremes(uint32_t start)
{
    Monitor m = {0};
    scan(&m, start, 350, 1050);
    Burst b = {
        .reading = { .pressure_cbar = 300, .bar_tenths = 30,
                     .temperature_decic = 1090, .celsius = 109 },
        .pressure_min_cbar = 150, .pressure_max_cbar = 350,
        .temperature_min_decic = 1050, .temperature_max_decic = 1210
    };
    View v = monitor_step(&m, &b, start + 20);
    assert(v.pressure == SCREEN_LOW && v.bar_tenths == 15);
    assert(v.temperature == SCREEN_HOT && v.celsius == 121 && v.urgent);
    b.pressure_min_cbar = 199;
    b.temperature_max_decic = 1101;
    for (unsigned dt = 40; dt <= 800; dt += SCAN_MS) {
        v = monitor_step(&m, &b, start + dt);
        assert(v.pressure == SCREEN_LOW && v.temperature == SCREEN_HOT);
    }
    b.temperature_min_decic = 990;
    v = monitor_step(&m, &b, start + 820);
    assert(v.temperature_step && v.temperature == SCREEN_FAULT);

    /* Both warnings already active. The worst round alone reaches the
     * urgent step, although the mean change is much smaller. */
    m = (Monitor){0};
    scan(&m, start, 180, 1150);
    b = (Burst){
        .reading = { .pressure_cbar = 173, .bar_tenths = 17,
                     .temperature_decic = 1155, .celsius = 116 },
        .pressure_min_cbar = 150, .pressure_max_cbar = 180,
        .temperature_min_decic = 1150, .temperature_max_decic = 1170
    };
    v = monitor_step(&m, &b, start + 20);
    assert(v.urgent && v.bar_tenths == 15 && v.celsius == 117);
}

static void check_chatter(uint32_t start)
{
    Monitor m = {0};
    scan(&m, start, 270, 1140);
    unsigned inversions = 0;
    bool inverted = false;
    for (unsigned i = 1; i < 251; ++i) {
        int d = i % 2 ? 0 : 1;
        View v = scan(&m, start + i * SCAN_MS, 180 + d, 1150 - d);
        assert(v.pressure == SCREEN_LOW && v.temperature == SCREEN_HOT);
        if (!inverted && v.inverted)
            inversions++;
        inverted = v.inverted;
    }
    assert(inversions == 10);
}

int main(void)
{
    check_filters();
    check_startup();
    for (unsigned i = 0; i < 2; ++i) {
        uint32_t start = i ? UINT32_MAX - 307u : 100u;
        check_pulses(start);
        check_handoff(start);
        check_clear(start);
        check_faults(start);
        check_steps(start);
        check_extremes(start);
        check_chatter(start);
    }
    puts("Monitor tests passed");
    return 0;
}
