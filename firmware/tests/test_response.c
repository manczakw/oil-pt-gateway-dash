#include "monitor.h"

#include <assert.h>
#include <math.h>
#include <stdio.h>

/* Nominal Rev J timing model, not an MCU or OLED timing measurement.
 * The pressure step is at J2.2, with excitation fixed at 5.00 V.
 * R54 || R3 = 5 kOhm, C9 = 470 nF. The modeled round is five
 * conversions at about 22.44 us each, excluding software overhead. */
enum { PERIOD_US = SCAN_MS * 1000, ROUND_US = 112, BURST_US = ROUND_US * BURST_ROUNDS };
static const Calibration nominal = NOMINAL_CALIBRATION;

static void check_step(double end_bar)
{
    unsigned best = UINT32_MAX, worst = 0;
    for (unsigned phase = 0; phase < PERIOD_US; phase += 10) {
        Monitor monitor = {0};
        unsigned step_us = PERIOD_US + phase;
        bool seen = false;
        for (unsigned start = 0; start <= 3 * PERIOD_US; start += PERIOD_US) {
            Sample samples[BURST_ROUNDS];
            for (unsigned i = 0; i < BURST_ROUNDS; ++i) {
                unsigned t = start + i * ROUND_US + 20;
                double pressure = 5;
                if (t >= step_us)
                    pressure = end_bar + (5 - end_bar) * exp(-(double)(t - step_us) / 2350);
                samples[i] = (Sample){
                    .ms = start / 1000, .vref = 1500, .input = 1624, .ntc = 118,
                    .excitation = 2482,
                    .pressure = (uint16_t)lround((500 + 400 * pressure) * 4095 / 6600)
                };
            }
            Burst burst = measure_burst(samples, start / 1000, 1650, &nominal);
            assert(!burst.reading.faults);
            View v = monitor_step(&monitor, &burst, start / 1000);
            if (burst.pressure_min_cbar > LOW_CBAR) {
                assert(v.pressure == SCREEN_NONE);
                continue;
            }
            assert(v.pressure == SCREEN_LOW && v.inverted && v.bar_tenths <= 18);
            unsigned elapsed = start + BURST_US - step_us;
            if (elapsed < best)
                best = elapsed;
            if (elapsed > worst)
                worst = elapsed;
            seen = true;
            break;
        }
        assert(seen);
    }
    printf("J2.2 step 5.0 to %.1f bar, 2000 phases, modeled LOW burst ends after %u..%u us\n",
           end_bar, best, worst);
    assert(worst - best <= PERIOD_US && worst < 2 * PERIOD_US);
}

int main(void)
{
    check_step(0.0);
    check_step(1.0);
    check_step(1.7);
    return 0;
}
