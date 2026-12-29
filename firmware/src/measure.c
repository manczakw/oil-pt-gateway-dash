#include "measure.h"

enum { ADC_FS = 4095, Q5 = 32, Q4 = 16 };

/* Bounds also protect every 32-bit product below, including the sum
 * of both supply drops multiplied by 4095 * 32. */
static bool valid_calibration(const Calibration *c)
{
    return c && c->pressure_gain >= 9800 && c->pressure_gain <= 10200 &&
           c->excitation_gain >= 9800 && c->excitation_gain <= 10200 &&
           c->bias_mv >= 2450 && c->bias_mv <= 2550 &&
           c->pullup_ohm >= 4600 && c->pullup_ohm <= 4800 &&
           c->feed_uv <= 20000 && c->return_uv <= 20000 &&
           c->feed_uv + c->return_uv <= 30000 &&
           c->pressure_uv <= 5000 && c->ntc_lead_deciohm <= 10;
}

static unsigned rounded(unsigned numerator, unsigned denominator)
{
    return (numerator + denominator / 2u) / denominator;
}

/* Bosch PST-F 1, 54249355 p. 2, tenths of an ohm from -40 to 150 C. */
static const uint32_t ntc_curve[] = {
    448640, 255240, 150670, 91950, 57840, 37400, 24800, 16830, 11670, 8240,
    5940, 4349, 3234, 2440, 1866, 1445, 1133, 899, 719, 581
};

/* For each interval, estimate its midpoint resistance M by interpolating
 * log(R) against 1/Kelvin. The integer weight is the nearest value to
 * 128 * (Rcold - M) / (M - Rhot). See tests/test_ntc.c for the model. */
static const uint8_t ntc_weight[] = {
    177, 173, 170, 168, 165, 163, 161, 159, 157, 155,
    154, 153, 152, 150, 149, 148, 147, 147, 146
};
enum { NTC_INTERVALS = sizeof ntc_curve / sizeof ntc_curve[0] - 1 };
_Static_assert(sizeof ntc_weight / sizeof ntc_weight[0] == NTC_INTERVALS,
               "One weight per Bosch interval");

void ntc_temperature(unsigned deciohm, Reading *result)
{
    result->celsius = INVALID_TEMPERATURE;
    result->temperature_decic = INVALID_DECIC;
    if (deciohm > ntc_curve[0] || deciohm < ntc_curve[NTC_INTERVALS])
        return;

    for (unsigned i = 0; i < NTC_INTERVALS; ++i) {
        if (deciohm >= ntc_curve[i + 1]) {
            /* The fraction a / (a + b) passes through both endpoints.
             * Largest rounded numerator = 100.5 * 128 * 193400 < 2^32. */
            unsigned a = 128u * (ntc_curve[i] - deciohm);
            unsigned b = ntc_weight[i] * (deciohm - ntc_curve[i + 1]);
            int base = -40 + (int)i * 10;
            result->celsius = base + (int)rounded(10u * a, a + b);
            result->temperature_decic = base * 10 + (int)rounded(100u * a, a + b);
            return;
        }
    }
}

static unsigned resistance(unsigned code, unsigned bias_q4, unsigned ground_q4,
                           const Calibration *cal)
{
    /* R4 sees Vbias - Vnode. Only the sensor side of the divider sees
     * the remote ground lift. R57 and R44 feed a high impedance input. */
    unsigned voltage_q4 = code * Q4;
    if (voltage_q4 >= bias_q4)
        return UINT32_MAX;
    if (voltage_q4 <= ground_q4)
        return 0;
    unsigned r = rounded(10u * cal->pullup_ohm * (voltage_q4 - ground_q4),
                         bias_q4 - voltage_q4);
    return r > cal->ntc_lead_deciohm ? r - cal->ntc_lead_deciohm : 0;
}

static void temperature(unsigned code, Reading *result, const Calibration *cal)
{
    if (code == 0 || code >= ADC_FS)
        return;

    unsigned bias_q4 = rounded(cal->bias_mv * ADC_FS * Q4, result->vdda_mv);
    unsigned ground_q4 = rounded(cal->return_uv * ADC_FS * Q4, 1000u * result->vdda_mv);
    unsigned measured = resistance(code, bias_q4, ground_q4, cal);
    unsigned r = measured;
    unsigned last = NTC_INTERVALS;

    /* Rounding both IN2 and VREFINT can move the cold endpoint by more
     * than one IN2 count. At the hot end IN2 is only about 38 counts. */
    if (r > ntc_curve[0]) {
        if (code < 2 || resistance(code - 2u, bias_q4, ground_q4, cal) > ntc_curve[0])
            return;
        r = ntc_curve[0];
    } else if (r < ntc_curve[last]) {
        if (resistance(code + 1u, bias_q4, ground_q4, cal) < ntc_curve[last])
            return;
        r = ntc_curve[last];
    }

    result->ntc_deciohm = measured;
    ntc_temperature(r, result);
}

/* Retain 1/32 ADC count through both gain corrections and the ratio. */
static unsigned corrected(unsigned code, unsigned gain)
{
    return rounded(code * gain * Q5, 10000u);
}

static void pressure(unsigned raw, unsigned excitation, Reading *result,
                     const Calibration *cal)
{
    if (!raw || raw >= ADC_FS)
        return;
    /* Reconstruct pressure signal relative to Bosch pin 4. */
    int code = (int)corrected(raw, cal->pressure_gain);
    code += (int)rounded((unsigned)cal->pressure_uv * ADC_FS * Q5, 2000u * result->vdda_mv);
    code -= (int)rounded((unsigned)cal->return_uv * ADC_FS * Q5, 2000u * result->vdda_mv);
    /* R54/R3 halve J2.2, R72/R73 pass 2/5 of J2.3. The common ADC
     * reference cancels. Vout at 5 V in mV = 4000 * IN0 / IN6.
     * Keep the full ratio for pressure instead of rounding mV first.
     * At 0 and 10 bar, 8*IN0 equals IN6 and 9*IN6 respectively.
     * At full scale IN6 rounding is amplified by 9/8. Allow 1.5
     * IN0 counts there for the two ADC roundings and gain resolution,
     * and one at zero. Never extrapolate beyond 10 bar. */
    int delta = 8 * code - (int)excitation;
    if (delta < -8 * Q5 || delta > 8 * (int)excitation + 12 * Q5)
        return;
    unsigned span = 8u * excitation;
    unsigned offset = delta > 0 ? (unsigned)delta : 0u;
    if (offset > span)
        offset = span;
    result->pressure_5v_mv = rounded(4000u * (unsigned)code, excitation);
    result->bar_tenths = (int)rounded(100u * offset, span);
    result->pressure_cbar = (int)rounded(1000u * offset, span);
}

static unsigned excitation_mv(unsigned code_q5, unsigned vdda_mv)
{
    unsigned numerator = 5u * vdda_mv * code_q5;
    unsigned denominator = 2u * ADC_FS * Q5;
    /* Check limits before rounding the voltage for the debugger. */
    if (numerator < 4750u * denominator || numerator > 5250u * denominator)
        return 0;
    return rounded(numerator, denominator);
}

Reading measure(const Sample *sample, uint32_t now_ms, uint16_t vref_cal,
                const Calibration *cal)
{
    Reading result = {
        .bar_tenths = INVALID_PRESSURE, .celsius = INVALID_TEMPERATURE,
        .pressure_cbar = INVALID_CBAR, .temperature_decic = INVALID_DECIC
    };
    if (now_ms - sample->ms > MEASURE_MAX_AGE_MS) {
        result.faults = FAULT_STALE;
        return result;
    }
    if (sample->sensor_fault)
        result.faults |= FAULT_SENSOR;
    if (sample->display_fault)
        result.faults |= FAULT_DISPLAY;
    if (!valid_calibration(cal)) {
        result.faults |= FAULT_CALIBRATION;
        return result;
    }

    /* DS12992 tables 6 and 24. Screen the 3 V factory word at roughly
     * 1.10 to 1.32 V and require a plausible Rev J digital rail. */
    unsigned ref = sample->vref;
    if (vref_cal < 1500 || vref_cal > 1800 || ref == 0 || ref >= ADC_FS ||
        3000u * vref_cal < 3000u * ref || 3000u * vref_cal > 3600u * ref) {
        result.faults |= FAULT_REFERENCE;
        return result;
    }
    result.vdda_mv = rounded(3000u * vref_cal, ref);

    if (sample->input > 0 && sample->input < ADC_FS)
        result.input_mv = rounded(11u * result.vdda_mv * sample->input, ADC_FS);
    else
        result.faults |= FAULT_INPUT;

    unsigned excitation = 0;
    if (sample->excitation > 0 && sample->excitation < ADC_FS) {
        unsigned board = corrected(sample->excitation, cal->excitation_gain);
        result.excitation_mv = excitation_mv(board, result.vdda_mv);
        if (result.excitation_mv) {
            unsigned drop = cal->feed_uv + cal->return_uv;
            excitation = board - rounded(drop * ADC_FS * Q5, 2500u * result.vdda_mv);
            result.sensor_mv = excitation_mv(excitation, result.vdda_mv);
        }
    }
    if (!result.sensor_mv)
        result.faults |= FAULT_EXCITATION;
    if (sample->sensor_fault)
        return result;

    if (result.sensor_mv) {
        pressure(sample->pressure, excitation, &result, cal);
        if (result.bar_tenths == INVALID_PRESSURE)
            result.faults |= FAULT_PRESSURE;
    }
    temperature(sample->ntc, &result, cal);
    if (result.celsius == INVALID_TEMPERATURE)
        result.faults |= FAULT_NTC;
    return result;
}
