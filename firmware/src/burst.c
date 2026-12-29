#include "burst.h"

/* Convert individual pairs before averaging. A short fault in a single
 * round must never be averaged into a credible pressure or temperature. */
static int nearest(int sum, int divisor)
{
    return (sum + (sum < 0 ? -divisor / 2 : divisor / 2)) / divisor;
}

static void extend(int value, int *low, int *high)
{
    if (value < *low)
        *low = value;
    if (value > *high)
        *high = value;
}

Burst measure_burst(const Sample samples[BURST_ROUNDS], uint32_t now_ms,
                    uint16_t vref_cal, const Calibration *cal)
{
    Burst b = {0};
    Reading *out = &b.reading;
    bool pressure_ok = true, temperature_ok = true, board_ok = true;
    for (unsigned i = 0; i < BURST_ROUNDS; ++i) {
        Reading r = measure(&samples[i], now_ms, vref_cal, cal);
        if (!i) {
            b.pressure_min_cbar = b.pressure_max_cbar = r.pressure_cbar;
            b.temperature_min_decic = b.temperature_max_decic = r.temperature_decic;
            /* Keep independent digit rounding for stable inputs. */
            out->bar_tenths = r.bar_tenths;
            out->celsius = r.celsius;
        }
        pressure_ok &= r.pressure_cbar != INVALID_CBAR;
        temperature_ok &= r.temperature_decic != INVALID_DECIC;
        board_ok &= r.excitation_mv != 0;
        extend(r.pressure_cbar, &b.pressure_min_cbar, &b.pressure_max_cbar);
        extend(r.temperature_decic, &b.temperature_min_decic, &b.temperature_max_decic);
        out->faults |= r.faults;
        out->pressure_cbar += r.pressure_cbar;
        out->temperature_decic += r.temperature_decic;
        out->pressure_5v_mv += r.pressure_5v_mv;
        out->ntc_deciohm += r.ntc_deciohm;
        out->vdda_mv += r.vdda_mv;
        out->input_mv += r.input_mv;
        out->excitation_mv += r.excitation_mv;
        out->sensor_mv += r.sensor_mv;
    }

    bool ref_ok = !(out->faults & (FAULT_REFERENCE | FAULT_STALE | FAULT_CALIBRATION));
    out->vdda_mv = ref_ok ? nearest(out->vdda_mv, BURST_ROUNDS) : 0;
    out->input_mv = ref_ok && !(out->faults & FAULT_INPUT) ? nearest(out->input_mv, BURST_ROUNDS) : 0;
    out->excitation_mv = board_ok ? nearest(out->excitation_mv, BURST_ROUNDS) : 0;
    out->sensor_mv = ref_ok && !(out->faults & FAULT_EXCITATION)
        ? nearest(out->sensor_mv, BURST_ROUNDS) : 0;

    if (pressure_ok) {
        if (b.pressure_min_cbar != b.pressure_max_cbar)
            out->bar_tenths = nearest(out->pressure_cbar, 10 * BURST_ROUNDS);
        out->pressure_cbar = nearest(out->pressure_cbar, BURST_ROUNDS);
        out->pressure_5v_mv = nearest(out->pressure_5v_mv, BURST_ROUNDS);
    } else {
        out->pressure_cbar = b.pressure_min_cbar = b.pressure_max_cbar = INVALID_CBAR;
        out->bar_tenths = INVALID_PRESSURE;
        out->pressure_5v_mv = 0;
    }
    if (temperature_ok) {
        if (b.temperature_min_decic != b.temperature_max_decic)
            out->celsius = nearest(out->temperature_decic, 10 * BURST_ROUNDS);
        out->temperature_decic = nearest(out->temperature_decic, BURST_ROUNDS);
        out->ntc_deciohm = nearest(out->ntc_deciohm, BURST_ROUNDS);
    } else {
        out->temperature_decic = b.temperature_min_decic = b.temperature_max_decic = INVALID_DECIC;
        out->celsius = INVALID_TEMPERATURE;
        out->ntc_deciohm = 0;
    }
    return b;
}
