#include "measure.h"

#include <assert.h>
#include <limits.h>
#include <math.h>
#include <stdio.h>

/* Independent Bosch PST-F 1 table, 54249355 p. 2, in 0.1 ohm. */
static const unsigned knot[] = {
    448640, 255240, 150670, 91950, 57840, 37400, 24800, 16830, 11670, 8240,
    5940, 4349, 3234, 2440, 1866, 1445, 1133, 899, 719, 581
};

static void check_invalid(void)
{
    const unsigned invalid[] = {0, 580, 448641, UINT_MAX};
    for (unsigned i = 0; i < sizeof invalid / sizeof invalid[0]; ++i) {
        Reading r = { .celsius = 25, .temperature_decic = 250, .ntc_deciohm = 777 };
        ntc_temperature(invalid[i], &r);
        assert(r.celsius == INVALID_TEMPERATURE);
        assert(r.temperature_decic == INVALID_DECIC);
        assert(r.ntc_deciohm == 777);
    }
}

int main(void)
{
    check_invalid();
    int last_c = -40, last_decic = -400;
    unsigned count = 0;
    double max_linear = 0, max_model = 0, max_rounded = 0, max_hot = 0;

    for (int i = 0; i < 19; ++i) {
        int base = -40 + 10 * i;
        unsigned cold = knot[i], hot = knot[i + 1];
        /* Constant beta only within this adjacent pair. The comparison is
         * against a nominal curve, independent of ADC and sensor errors. */
        double t0 = base + 273.15, t1 = t0 + 10.0;
        double beta = log((double)cold / hot) / (1.0 / t0 - 1.0 / t1);
        double mid = cold * exp(beta * (1.0 / (t0 + 5.0) - 1.0 / t0));
        unsigned weight = (unsigned)lround(128.0 * (cold - mid) / (mid - hot));

        /* Include a shared endpoint only once. */
        for (unsigned x = cold - (i != 0); x >= hot; --x) {
            Reading r = { .ntc_deciohm = 777 };
            ntc_temperature(x, &r);
            assert(r.ntc_deciohm == 777);
            assert(r.celsius >= last_c && r.temperature_decic >= last_decic);
            last_c = r.celsius;
            last_decic = r.temperature_decic;
            if (x == cold || x == hot) {
                int expected = x == cold ? base : base + 10;
                assert(r.celsius == expected && r.temperature_decic == 10 * expected);
            }

            /* Regenerate each weight and check both roundings with wider
             * arithmetic than the MCU uses. */
            uint64_t a = 128ull * (cold - x), b = (uint64_t)weight * (x - hot);
            uint64_t den = a + b;
            assert(100 * a + den / 2 <= UINT32_MAX);
            assert(r.celsius == base + (int)((10 * a + den / 2) / den));
            assert(r.temperature_decic == 10 * base + (int)((100 * a + den / 2) / den));

            double ref = 1.0 / (1.0 / t0 + log((double)x / cold) / beta) - 273.15;
            double linear = base + 10.0 * (cold - x) / (cold - hot);
            double model = base + 10.0 * (double)a / (double)den;
            double reported = r.temperature_decic / 10.0;
            max_linear = fmax(max_linear, fabs(linear - ref));
            max_model = fmax(max_model, fabs(model - ref));
            max_rounded = fmax(max_rounded, fabs(reported - ref));
            if (base >= 100)
                max_hot = fmax(max_hot, fabs(reported - ref));
            ++count;
        }
    }
    assert(count == 448060);
    assert(max_linear > 0.80 && max_model < 0.017);
    assert(max_rounded < 0.066 && max_hot < 0.056);
    printf("NTC tests passed for %u values. Max difference from local beta in C "
           "linear %.4f, rational %.4f, rounded %.4f, rounded at 100-150 C %.4f\n",
           count, max_linear, max_model, max_rounded, max_hot);
    return 0;
}
