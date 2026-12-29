#include "measure.h"

#include <assert.h>
#include <stdio.h>
#include <stdlib.h>

/* 3.3 V ADC, 5 V excitation, 2.50 V pressure, 2480 ohm NTC,
 * 14.4 V after D2. Factory and VREFINT counts are synthetic. */
static const Calibration defaults = NOMINAL_CALIBRATION;
static const Sample nominal = {
    .ms = 1234, .pressure = 1551, .excitation = 2482,
    .ntc = 1072, .input = 1624, .vref = 1500
};

static Reading convert(Sample s)
{
    return measure(&s, s.ms, 1650, &defaults);
}

static void check_unavailable(Reading r, unsigned faults)
{
    assert(r.faults == faults);
    assert(r.bar_tenths == INVALID_PRESSURE && r.celsius == INVALID_TEMPERATURE);
    assert(r.pressure_cbar == INVALID_CBAR && r.temperature_decic == INVALID_DECIC);
    assert(!r.vdda_mv && !r.input_mv && !r.excitation_mv);
    assert(!r.pressure_5v_mv && !r.ntc_deciohm);
}

static void check_freshness_and_reference(void)
{
    Sample s = nominal;
    s.ms = UINT32_MAX - 100u;
    assert(measure(&s, 149, 1650, &defaults).faults == 0);
    check_unavailable(measure(&s, 150, 1650, &defaults), FAULT_STALE);
    check_unavailable(measure(&s, s.ms - 1, 1650, &defaults), FAULT_STALE);
    check_unavailable(measure(&s, s.ms, 0, &defaults), FAULT_REFERENCE);
    check_unavailable(measure(&s, s.ms, UINT16_MAX, &defaults), FAULT_REFERENCE);
    s.vref = 100;
    check_unavailable(measure(&s, s.ms, 110, &defaults), FAULT_REFERENCE);
    s.vref = 1650;
    assert(convert(s).vdda_mv == 3000);
    s.vref = 1375;
    assert(convert(s).vdda_mv == 3600);

    const uint16_t bad[] = {0, 1374, 1651, 4095, UINT16_MAX};
    for (unsigned i = 0; i < sizeof bad / sizeof bad[0]; ++i) {
        s.vref = bad[i];
        check_unavailable(convert(s), FAULT_REFERENCE);
    }
}

static void check_pressure(void)
{
    Sample s = nominal;
    s.pressure = 310;  /* 0.50 V at J2.2 */
    assert(convert(s).bar_tenths == 0);
    s.pressure = 2792; /* 4.50 V at J2.2 */
    assert(convert(s).bar_tenths == 100);

    /* Sweep the valid excitation band at 0.01 bar resolution. */
    for (unsigned e = 2358; e <= 2605; ++e) {
        s.excitation = (uint16_t)e;
        for (int p = 0; p <= 1000; ++p) {
            double ratio = 0.1 + 0.08 * (p / 100.0);
            s.pressure = (uint16_t)(e * ratio / 0.8 + 0.5);
            Reading r = convert(s);
            assert(r.pressure_cbar == p && !r.faults);
            if (p % 10 == 0)
                assert(r.bar_tenths == p / 10);
        }
    }

    s.excitation = 2480;
    s.pressure = 309;
    assert(convert(s).bar_tenths == 0);
    assert(convert(s).pressure_cbar == 0);
    s.pressure = 2791;
    assert(convert(s).bar_tenths == 100);
    assert(convert(s).pressure_cbar == 1000);
    const uint16_t bad[] = {0, 308, 2792, 4095, UINT16_MAX};
    for (unsigned i = 0; i < sizeof bad / sizeof bad[0]; ++i) {
        s.pressure = bad[i];
        Reading r = convert(s);
        assert(r.faults == FAULT_PRESSURE);
        assert(r.bar_tenths == INVALID_PRESSURE && r.celsius == 20);
        assert(r.pressure_cbar == INVALID_CBAR && r.temperature_decic == 200);
        assert(!r.pressure_5v_mv && r.ntc_deciohm);
    }
}

static uint16_t adc(double mv, int vdda)
{
    return (uint16_t)(4095.0 * mv / vdda + 0.5);
}

static void check_supply_tracking(void)
{
    /* Forward model from physical voltages. Quantize each converter
     * input independently, including VREFINT. Stay 10 mV inside the
     * excitation limits so quantization alone cannot reject a sample. */
    const int pressures[] = {0, 140, 180, 200, 270, 340, 450, 500, 1000};
    int peak_mv = 0, peak_cbar = 0;
    Sample s = nominal;
    for (int vdda = 3000; vdda <= 3600; ++vdda) {
        s.vref = (uint16_t)(1650.0 * 3000 / vdda + 0.5);
        s.ntc = adc(2500.0 * 186.6 / (4700 + 186.6), vdda); /* 100 C */
        int fixed_ntc = convert(s).temperature_decic;
        for (int supply = 4760; supply <= 5240; supply += 10) {
            s.excitation = adc(supply * 20.0 / (30 + 20), vdda);
            for (unsigned i = 0; i < sizeof pressures / sizeof pressures[0]; ++i) {
                int at_5v = 500 + 4 * pressures[i];
                double out = at_5v * (supply / 5000.0);
                s.pressure = adc(out * 10 / (10 + 10), vdda);
                Reading r = convert(s);
                assert(!r.faults && abs((int)r.excitation_mv - supply) <= 4);
                assert(r.temperature_decic == fixed_ntc);
                int error_mv = abs((int)r.pressure_5v_mv - at_5v);
                int error_cbar = abs(r.pressure_cbar - pressures[i]);
                if (error_mv > peak_mv)
                    peak_mv = error_mv;
                if (error_cbar > peak_cbar)
                    peak_cbar = error_cbar;
            }
        }
    }
    printf("Supply sweep peak error %d mV at 5 V, %d cbar\n", peak_mv, peak_cbar);
    assert(peak_mv <= 2 && peak_cbar <= 1);
}

static void check_independent_rounding(void)
{
    /* Rounding the fractional readings a second time would change the
     * original whole-degree and tenth-bar results at these boundaries. */
    Sample s = nominal;
    s.pressure = 1563;
    s.ntc = 2379;
    Reading r = convert(s);
    assert(!r.faults && r.bar_tenths == 50 && r.pressure_cbar == 505);
    assert(r.celsius == -21 && r.temperature_decic == -205);
    s.ntc = 38;
    r = convert(s);
    assert(r.celsius == 150 && r.temperature_decic == 1498);
}

static void check_temperature(void)
{
    Sample s = nominal;
    /* Independent ADC vectors from the Bosch table at 10 C increments. */
    const uint16_t codes[] = {
        2808, 2620, 2365, 2053, 1712, 1375, 1072, 818, 617, 463,
        348, 263, 200, 153, 118, 93, 73, 58, 47, 38
    };
    for (unsigned i = 0; i < sizeof codes / sizeof codes[0]; ++i) {
        s.ntc = codes[i];
        Reading r = convert(s);
        assert(!r.faults && r.celsius == (int)i * 10 - 40);
    }
    s.ntc = 952; /* 2080.9 ohms. The NTC curve is nonlinear. */
    assert(convert(s).temperature_decic == 244);
    s.ntc = 82;
    assert(convert(s).temperature_decic == 1151);
    s.ntc = 83;
    assert(convert(s).temperature_decic == 1145);
    int last = 150;
    int last_decic = 1500;
    for (unsigned code = 37; code <= 2810; ++code) {
        s.ntc = (uint16_t)code;
        Reading r = convert(s);
        assert(!r.faults && r.celsius >= -40 && r.celsius <= last);
        assert(r.temperature_decic >= -400 && r.temperature_decic <= last_decic);
        assert(r.temperature_decic >= 10 * r.celsius - 5);
        assert(r.temperature_decic <= 10 * r.celsius + 5);
        last = r.celsius;
        last_decic = r.temperature_decic;
    }
    const uint16_t bad[] = {0, 36, 2811, 3102, 4095, UINT16_MAX};
    for (unsigned i = 0; i < sizeof bad / sizeof bad[0]; ++i) {
        s.ntc = bad[i];
        Reading r = convert(s);
        assert(r.faults == FAULT_NTC);
        assert(r.celsius == INVALID_TEMPERATURE && r.bar_tenths == 50);
        assert(r.temperature_decic == INVALID_DECIC && r.pressure_cbar == 500);
        assert(!r.ntc_deciohm && r.pressure_5v_mv);
    }

    /* Forward model every Bosch table point, in ohms. The NTC
     * is pulled up to 2.5 V, even when J2.3 is unavailable. */
    const double ohms[] = {
        44864, 25524, 15067, 9195, 5784, 3740, 2480, 1683, 1167, 824,
        594, 434.9, 323.4, 244, 186.6, 144.5, 113.3, 89.9, 71.9, 58.1
    };
    s.excitation = 0;
    int peak_decic = 0;
    for (int mv = 3000; mv <= 3600; ++mv) {
        s.vref = (uint16_t)(1650.0 * 3000 / mv + 0.5);
        for (unsigned i = 0; i < sizeof ohms / sizeof ohms[0]; ++i) {
            s.ntc = adc(2500.0 * ohms[i] / (4700 + ohms[i]), mv);
            Reading r = convert(s);
            assert(r.faults == FAULT_EXCITATION && r.ntc_deciohm && !r.pressure_5v_mv);
            int error = abs(r.temperature_decic - ((int)i * 100 - 400));
            if (error > peak_decic)
                peak_decic = error;
            if (i == 0)
                assert(r.celsius == -40);
        }
        assert(convert(s).celsius >= 149);
    }
    printf("NTC sweep peak error %d tenths of a degree C\n", peak_decic);
    assert(peak_decic <= 7);
}

static void check_faults(void)
{
    Sample s = nominal;
    Reading r = convert(s);
    assert(!r.faults && r.vdda_mv == 3300 && r.excitation_mv == 5000);
    assert(r.input_mv == 14396 && r.celsius == 20 && r.bar_tenths == 50);
    assert(r.pressure_cbar == 500 && r.temperature_decic == 200);
    assert(r.pressure_5v_mv == 2500 && abs((int)r.ntc_deciohm - 24800) < 20);

    s.display_fault = true;
    r = convert(s);
    assert(r.faults == FAULT_DISPLAY && r.celsius == 20 && r.bar_tenths == 50);
    assert(r.pressure_cbar == 500 && r.temperature_decic == 200);
    s.sensor_fault = true;
    r = convert(s);
    assert(r.faults == (FAULT_SENSOR | FAULT_DISPLAY));
    assert(r.bar_tenths == INVALID_PRESSURE && r.celsius == INVALID_TEMPERATURE);
    assert(r.pressure_cbar == INVALID_CBAR && r.temperature_decic == INVALID_DECIC);
    assert(!r.pressure_5v_mv && !r.ntc_deciohm);
    assert(r.input_mv == 14396 && r.excitation_mv == 5000);

    s = nominal;
    /* Code 2606 is 5250.18 mV, outside the band before rounding. */
    const uint16_t bad[] = {0, 2357, 2606, 2607, 4095, UINT16_MAX};
    for (unsigned i = 0; i < sizeof bad / sizeof bad[0]; ++i) {
        s.excitation = bad[i];
        r = convert(s);
        assert(r.faults == FAULT_EXCITATION && !r.excitation_mv);
        assert(r.bar_tenths == INVALID_PRESSURE && r.celsius == 20);
        assert(r.pressure_cbar == INVALID_CBAR && r.temperature_decic == 200);
    }
    s = nominal;
    s.input = 0;
    assert(convert(s).faults == FAULT_INPUT);
    s.input = 4095;
    r = convert(s);
    assert(r.faults == FAULT_INPUT && !r.input_mv);
    assert(r.bar_tenths == 50 && r.celsius == 20);
    assert(r.pressure_cbar == 500 && r.temperature_decic == 200);
}

int main(void)
{
    check_freshness_and_reference();
    check_pressure();
    check_supply_tracking();
    check_independent_rounding();
    check_temperature();
    check_faults();
    puts("Measurement tests passed");
    return 0;
}
