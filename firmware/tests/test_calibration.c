#include "measure.h"

#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

static const Calibration nominal = NOMINAL_CALIBRATION;

static unsigned adc(double mv, int vdda)
{
    return (unsigned)lround(4095 * mv / vdda);
}

static Reading read_at(const Sample *s, const Calibration *c)
{
    return measure(s, s->ms, 1650, c);
}

static void check_invalid(void)
{
    const Sample s = { .vref = 1500, .pressure = 1551, .excitation = 2482,
                       .ntc = 1072, .input = 1624 };
    Calibration bad[14];
    for (unsigned i = 0; i < 14; ++i)
        bad[i] = nominal;
    bad[0].pressure_gain = 9799;
    bad[1].pressure_gain = 10201;
    bad[2].excitation_gain = 9799;
    bad[3].excitation_gain = 10201;
    bad[4].bias_mv = 2449;
    bad[5].bias_mv = 2551;
    bad[6].pullup_ohm = 4599;
    bad[7].pullup_ohm = 4801;
    bad[8].feed_uv = 20001;
    bad[9].return_uv = 20001;
    bad[10].feed_uv = 15000;
    bad[10].return_uv = 15001;
    bad[11].pressure_uv = 5001;
    bad[12].ntc_lead_deciohm = 11;
    bad[13].pressure_gain = UINT16_MAX;
    for (unsigned i = 0; i < 14; ++i) {
        Reading r = read_at(&s, &bad[i]);
        assert(r.faults == FAULT_CALIBRATION && !r.sensor_mv);
        assert(r.pressure_cbar == INVALID_CBAR && r.temperature_decic == INVALID_DECIC);
    }
    assert(read_at(&s, NULL).faults == FAULT_CALIBRATION);
}

static void check_sensor_rail(void)
{
    Calibration c = nominal;
    c.feed_uv = 10000;
    c.return_uv = 20000;
    c.pressure_uv = 5000;
    c.ntc_lead_deciohm = 10;
    Sample s = { .vref = 1500, .pressure = 1551, .excitation = adc(4760 * 0.4, 3300),
                 .ntc = 1072, .input = 1624 };
    Reading r = read_at(&s, &c);
    assert(r.faults == FAULT_EXCITATION && r.pressure_cbar == INVALID_CBAR);
    assert(abs((int)r.excitation_mv - 4760) <= 1 && !r.sensor_mv && r.ntc_deciohm);
    /* A cable correction must never rescue an out-of-spec board supply. */
    s.excitation = adc(5260 * 0.4, 3300);
    r = read_at(&s, &c);
    assert(r.faults == FAULT_EXCITATION && !r.excitation_mv && !r.sensor_mv);
    s.excitation = adc(5000 * 0.4, 3300);
    s.sensor_fault = true;
    r = read_at(&s, &c);
    assert(r.faults == FAULT_SENSOR && r.sensor_mv == 4970 && !r.ntc_deciohm);
    assert(r.temperature_decic == INVALID_DECIC && r.pressure_cbar == INVALID_CBAR);
    s.sensor_fault = false;
    const unsigned invalid[] = {0, 1, 4095, UINT16_MAX};
    for (unsigned i = 0; i < sizeof invalid / sizeof invalid[0]; ++i) {
        s.pressure = s.ntc = invalid[i];
        r = read_at(&s, &c);
        assert(r.faults == (FAULT_PRESSURE | FAULT_NTC));
    }
    c = nominal;
    c.feed_uv = 1000;
    s.ntc = 1072;
    s.excitation = 2358;
    s.pressure = 1551;
    r = read_at(&s, &c);
    assert(r.faults == FAULT_EXCITATION && r.excitation_mv == 4751 && !r.sensor_mv);
    c = nominal;
    c.pressure_gain = 10085;
    c.excitation_gain = 10099;
    s.pressure = 2769;
    s.excitation = 2457;
    r = read_at(&s, &c);
    assert(!r.faults && r.pressure_cbar == 1000 && r.bar_tenths == 100);
    s.pressure++;
    assert(read_at(&s, &c).faults == FAULT_PRESSURE);
}

static double part(unsigned corner, unsigned index, double value)
{
    return value * ((corner >> index) & 1 ? 1.01 : 0.99);
}

static void check_dividers(void)
{
    /* Forward circuit model. Exercise all independent ±1% divider
     * combinations, before and after calibration. No sensor error. */
    const int pressures[] = {0, 140, 180, 200, 270, 450, 500, 900, 1000};
    const int vddas[] = {3000, 3300, 3600};
    const int supplies[] = {4850, 5000, 5150};
    double minimum = 10, maximum = 0;
    int peak = 0, untrimmed = 0;
    unsigned count = 0;
    for (unsigned i = 0; i < 16; ++i) {
        double r3 = part(i, 0, 10), r54 = part(i, 1, 10);
        double r72 = part(i, 2, 30), r73 = part(i, 3, 20);
        double dp = r3 / (r3 + r54), de = r73 / (r72 + r73);
        double untrimmed_low = 3.05 * (0.8 * dp / de) - 1.25;
        minimum = fmin(minimum, untrimmed_low);
        maximum = fmax(maximum, untrimmed_low);
        Calibration c = nominal;
        c.pressure_gain = (uint16_t)lround(5000 / dp);
        c.excitation_gain = (uint16_t)lround(4000 / de);
        for (unsigned j = 0; j < 3; ++j) {
            int vdda = vddas[j];
            Sample s = { .vref = (uint16_t)lround(4950000.0 / vdda), .ntc = 118, .input = 1624 };
            for (unsigned k = 0; k < 3; ++k) {
                int supply = supplies[k];
                s.excitation = adc(supply * de, vdda);
                for (unsigned p = 0; p < sizeof pressures / sizeof pressures[0]; ++p) {
                    int target = pressures[p];
                    s.pressure = adc(supply * (0.1 + target * 0.0008) * dp, vdda);
                    Reading r = read_at(&s, &c);
                    assert(!r.faults && abs((int)r.sensor_mv - supply) <= 2);
                    int error = abs(r.pressure_cbar - target);
                    if (error > peak)
                        peak = error;
                    if (target == 180) {
                        Reading raw = read_at(&s, &nominal);
                        int before = abs(raw.pressure_cbar - target);
                        if (before > untrimmed)
                            untrimmed = before;
                    }
                    ++count;
                }
            }
        }
    }
    printf("At 1.8 bar, divider corners %.4f..%.4f bar. %u trimmed cases, peak %d cbar\n",
           minimum, maximum, count, peak);
    assert(untrimmed == 7 && peak <= 1);
}

static void check_harness(void)
{
    /* Supply and ground lift are measured under load. Only the NTC
     * signal conductor contributes extra resistance in this model. */
    Calibration c = nominal;
    c.feed_uv = 14000;
    c.return_uv = 9000;
    c.pressure_uv = 1200;
    c.ntc_lead_deciohm = 6;
    const double ohms[] = {2480, 323.4, 186.6, 144.5, 127.752, 113.3, 89.9, 71.9};
    const int temp[] = {200, 800, 1000, 1100, 1150, 1200, 1300, 1400};
    int before = 0, after = 0;
    for (unsigned i = 0; i < 4; ++i) {
        c.pullup_ohm = (i & 1) ? 4747 : 4653;
        c.bias_mv = (i & 2) ? 2512 : 2488;
        for (int mv = 3000; mv <= 3600; mv += 10) {
            Sample s = { .vref = (uint16_t)lround(4950000.0 / mv), .input = 1624 };
            s.excitation = adc(5000 * 0.4, mv);
            s.pressure = adc(((5000 - 14 - 9) * 0.244 + 9 - 1.2) * 0.5, mv);
            for (unsigned j = 0; j < sizeof ohms / sizeof ohms[0]; ++j) {
                double series = ohms[j] + 0.6;
                double node = 9 + (c.bias_mv - 9.0) * series / (c.pullup_ohm + series);
                s.ntc = adc(node, mv);
                Reading r = read_at(&s, &c);
                assert(!r.faults && abs(r.pressure_cbar - 180) <= 1);
                assert(abs((int)r.sensor_mv - 4977) <= 4);
                int error = abs(r.temperature_decic - temp[j]);
                if (error > after)
                    after = error;
                Reading raw = read_at(&s, &nominal);
                assert(!raw.faults);
                error = abs(raw.temperature_decic - temp[j]);
                if (error > before)
                    before = error;
            }
        }
    }
    printf("Synthetic harness peak temperature error, tenths C, nominal %d, corrected %d\n",
           before, after);
    assert(after <= 7 && before > 50);
}

int main(void)
{
    check_invalid();
    check_sensor_rail();
    check_dividers();
    check_harness();
    puts("Calibration tests passed");
    return 0;
}
