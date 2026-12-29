#include "burst.h"

#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

/* Quantized at VDDA 3.3 V, excitation 5 V, 3.4 bar (1.86 V at J2.2)
 * and 100 C (186.6 ohms under a 4.7k pull-up to 2.5 V). */
static const Sample nominal = {
    .pressure = 1154, .excitation = 2482, .ntc = 118, .input = 1624, .vref = 1500
};
static const Calibration defaults = NOMINAL_CALIBRATION;
enum { VREF_CAL = 1650 };
_Static_assert(BURST_ROUNDS == 4, "The exhaustive noise fixture covers four scans");

static void reset(Sample *s)
{
    for (unsigned i = 0; i < BURST_ROUNDS; ++i)
        s[i] = nominal;
}

static void check_faults(Burst b, unsigned faults, bool bad_pressure, bool bad_temp)
{
    Reading good = measure(&nominal, 0, VREF_CAL, &defaults);
    int p = bad_pressure ? INVALID_CBAR : good.pressure_cbar;
    int t = bad_temp ? INVALID_DECIC : good.temperature_decic;
    assert(b.reading.faults == faults);
    assert(b.reading.pressure_cbar == p && b.reading.temperature_decic == t);
    assert(b.pressure_min_cbar == p && b.pressure_max_cbar == p);
    assert(b.temperature_min_decic == t && b.temperature_max_decic == t);
    if (bad_pressure)
        assert(b.reading.bar_tenths == INVALID_PRESSURE);
    if (bad_temp)
        assert(b.reading.celsius == INVALID_TEMPERATURE);
}

static void check_rejection(void)
{
    Sample s[BURST_ROUNDS];
    for (unsigned i = 0; i < BURST_ROUNDS; ++i) {
        reset(s);
        s[i].pressure = 0;
        check_faults(measure_burst(s, 0, VREF_CAL, &defaults), FAULT_PRESSURE, true, false);
        s[i] = nominal;
        s[i].excitation = 0;
        check_faults(measure_burst(s, 0, VREF_CAL, &defaults), FAULT_EXCITATION, true, false);
        s[i] = nominal;
        s[i].ntc = 4095;
        check_faults(measure_burst(s, 0, VREF_CAL, &defaults), FAULT_NTC, false, true);
        s[i] = nominal;
        s[i].sensor_fault = true;
        check_faults(measure_burst(s, 0, VREF_CAL, &defaults), FAULT_SENSOR, true, true);
        s[i] = nominal;
        s[i].vref = 0;
        check_faults(measure_burst(s, 0, VREF_CAL, &defaults), FAULT_REFERENCE, true, true);
    }

    reset(s);
    s[0].display_fault = true;
    s[1].input = 0;
    check_faults(measure_burst(s, 0, VREF_CAL, &defaults),
                 FAULT_DISPLAY | FAULT_INPUT, false, false);
    s[2].ntc = 0;
    s[3].pressure = 4095;
    check_faults(measure_burst(s, 0, VREF_CAL, &defaults),
                 FAULT_DISPLAY | FAULT_INPUT | FAULT_NTC | FAULT_PRESSURE, true, true);

    /* No round contains a complete pair. Do not combine surviving channels. */
    reset(s);
    s[0].pressure = s[2].pressure = 0;
    s[1].ntc = s[3].ntc = 0;
    check_faults(measure_burst(s, 0, VREF_CAL, &defaults), FAULT_PRESSURE | FAULT_NTC, true, true);

    reset(s);
    for (unsigned i = 0; i < BURST_ROUNDS; ++i)
        s[i].ms = UINT32_MAX - 1u + i;
    /* The oldest sample alone crosses the age limit on the next tick. */
    check_faults(measure_burst(s, 248, VREF_CAL, &defaults), 0, false, false);
    check_faults(measure_burst(s, 249, VREF_CAL, &defaults), FAULT_STALE, true, true);
}

static void check_means(Burst b, int sum_p, int sum_t)
{
    /* Nearest integer, allowing either choice on an exact half. */
    assert(!b.reading.faults);
    assert(2 * abs(b.reading.pressure_cbar * BURST_ROUNDS - sum_p) <= BURST_ROUNDS);
    assert(2 * abs(b.reading.temperature_decic * BURST_ROUNDS - sum_t) <= BURST_ROUNDS);
}

static void check_pairing(void)
{
    /* Alternating supply and signal make a ratio of means disagree with
     * the mean of the paired readings. Exercise negative temperatures too. */
    Calibration cal = defaults;
    cal.pressure_gain = 9950;
    cal.bias_mv = 2490;
    Sample s[BURST_ROUNDS];
    reset(s);
    int sum_p = 0, sum_t = 0;
    for (unsigned i = 0; i < BURST_ROUNDS; ++i) {
        s[i].excitation = i % 2 ? 2359 : 2604;
        s[i].pressure = i % 2 ? 2650 : 330;
        s[i].ntc = i == 0 ? 1072 : 2379;
        Reading r = measure(&s[i], 0, VREF_CAL, &cal);
        assert(!r.faults);
        sum_p += r.pressure_cbar;
        sum_t += r.temperature_decic;
    }
    assert(sum_t < 0);
    check_means(measure_burst(s, 0, VREF_CAL, &cal), sum_p, sum_t);
}

static void check_excursions(void)
{
    Sample s[BURST_ROUNDS];
    Reading steady = measure(&nominal, 0, VREF_CAL, &defaults);
    for (unsigned i = 0; i < BURST_ROUNDS; ++i) {
        reset(s);
        s[i].pressure = 558; /* 1 bar */
        s[i].ntc = 58;       /* about 130 C */
        Reading event = measure(&s[i], 0, VREF_CAL, &defaults);
        Burst b = measure_burst(s, 0, VREF_CAL, &defaults);
        assert(!event.faults);
        check_means(b, 3 * steady.pressure_cbar + event.pressure_cbar,
                    3 * steady.temperature_decic + event.temperature_decic);
        assert(b.reading.pressure_cbar > 200 && b.reading.temperature_decic < 1100);
        assert(b.pressure_min_cbar == event.pressure_cbar && b.pressure_min_cbar < 180);
        assert(b.temperature_max_decic == event.temperature_decic && b.temperature_max_decic > 1150);
        assert(b.pressure_max_cbar == steady.pressure_cbar);
        assert(b.temperature_min_decic == steady.temperature_decic);
    }
}

typedef struct { double sum, squares; } Moments;

static void add(Moments *m, int value)
{
    m->sum += value;
    m->squares += (double)value * value;
}

static double deviation(Moments m, unsigned count)
{
    double mean = m.sum / count;
    return sqrt(m.squares / count - mean * mean);
}

static void check_noise(void)
{
    /* All 2^16 sign patterns for independent +/-2 ADC counts on IN0,
     * IN6, IN2 and VREFINT in each scan. This excludes correlated errors. */
    enum { CASES = 1u << (4 * BURST_ROUNDS) };
    Moments p = {0}, t = {0}, mean_p = {0}, mean_t = {0};
    for (unsigned pattern = 0; pattern < CASES; ++pattern) {
        Sample s[BURST_ROUNDS];
        reset(s);
        int sum_p = 0, sum_t = 0;
        for (unsigned i = 0; i < BURST_ROUNDS; ++i) {
            unsigned bits = pattern >> (4 * i);
            s[i].pressure = (uint16_t)(nominal.pressure + (bits & 1 ? 2 : -2));
            s[i].excitation = (uint16_t)(nominal.excitation + (bits & 2 ? 2 : -2));
            s[i].ntc = (uint16_t)(nominal.ntc + (bits & 4 ? 2 : -2));
            s[i].vref = (uint16_t)(nominal.vref + (bits & 8 ? 2 : -2));
            Reading r = measure(&s[i], 0, VREF_CAL, &defaults);
            assert(!r.faults);
            add(&p, r.pressure_cbar);
            add(&t, r.temperature_decic);
            sum_p += r.pressure_cbar;
            sum_t += r.temperature_decic;
        }
        Burst b = measure_burst(s, 0, VREF_CAL, &defaults);
        check_means(b, sum_p, sum_t);
        add(&mean_p, b.reading.pressure_cbar);
        add(&mean_t, b.reading.temperature_decic);
    }

    double p1 = deviation(p, CASES * BURST_ROUNDS) / 100;
    double p4 = deviation(mean_p, CASES) / 100;
    double t1 = deviation(t, CASES * BURST_ROUNDS) / 10;
    double t4 = deviation(mean_t, CASES) / 10;
    printf("Synthetic +/-2 counts at 3.4 bar, 100 C. Standard deviation, "
           "single to four scans %.5f to %.5f bar, %.3f to %.3f C\n", p1, p4, t1, t4);
    assert(p4 > 0 && p4 < 0.7 * p1);
    assert(t4 > 0 && t4 < 0.7 * t1);
}

int main(void)
{
    check_rejection();
    check_pairing();
    check_excursions();
    check_noise();
    puts("Burst tests passed");
    return 0;
}
