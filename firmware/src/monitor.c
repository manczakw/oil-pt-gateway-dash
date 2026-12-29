#include "monitor.h"

enum {
    RECOVER_MS = 400, CLEAR_MS = 500,
    PULSE_MS = 240, PERIOD_MS = 500,
    SCALE = 16, DIGIT = 10 * SCALE, DEADBAND = 7 * SCALE,
    FALL_CBAR = 30, RISE_DECIC = 20, STEP_DECIC = 100
};

static bool held(Channel *c, uint32_t ms, unsigned duration)
{
    if (!c->timing) {
        c->since = ms;
        c->timing = true;
    }
    return ms - c->since >= duration;
}

static enum ScreenAlert alert(const Channel *c, enum ScreenAlert kind)
{
    return c->fault ? SCREEN_FAULT : c->warning ? kind : SCREEN_NONE;
}

/* Recovery takes priority over clearing an existing warning. Never
 * include a bad burst in the display filter. */
static bool update(Channel *c, uint32_t ms, bool restart, int raw, int digit,
                   int extreme, bool pressure)
{
    if (restart)
        c->timing = false;
    if (raw == (pressure ? INVALID_CBAR : INVALID_DECIC)) {
        c->fault = true;
        c->timing = false;
        c->digit = pressure ? INVALID_PRESSURE : INVALID_TEMPERATURE;
        c->filtered = 0;
        return false;
    }
    /* A valid warning can bypass recovery once. If a loose connection
     * fails again within 400 ms, keep ERR until readings stabilize. */
    bool previous = c->warning;
    bool danger = pressure ? extreme <= LOW_CBAR : extreme >= HOT_DECIC;
    if (danger)
        c->warning = true;
    if (c->fault) {
        bool immediate = danger && !c->probation;
        if (!immediate && !held(c, ms, RECOVER_MS))
            return false;
        c->fault = c->timing = false;
        c->probation = immediate;
        c->resumed = ms;
        restart = true;
    } else if (c->probation) {
        if (restart)
            c->resumed = ms;
        if (ms - c->resumed >= RECOVER_MS)
            c->probation = false;
    }

    if (c->warning && (pressure ? extreme >= LOW_CLEAR_CBAR : extreme <= HOT_CLEAR_DECIC)) {
        if (held(c, ms, CLEAR_MS))
            c->warning = c->timing = false;
    } else {
        c->timing = false;
    }

    /* Compare the extreme with the previous filter state, even when
     * a badge is already visible. A mean can hide a one-round drop. */
    int excursion = extreme * SCALE - c->filtered;
    bool urgent = pressure ? excursion <= -FALL_CBAR * SCALE
                           : danger && excursion >= RISE_DECIC * SCALE;
    bool hidden = danger && (pressure ? raw > LOW_CBAR : raw < HOT_DECIC);
    if (raw != extreme && (urgent || hidden)) {
        raw = extreme;
        digit = (raw + 5) / 10;
    }
    int target = raw * SCALE;
    int delta = target - c->filtered;
    if (restart || previous != c->warning || urgent) {
        c->filtered = target;
        c->digit = digit;
        return urgent;
    }
    /* Pressure follows faster than the NTC. Use a little hysteresis
     * around each half-digit to avoid toggling the last place. */
    int step = delta / (pressure ? 4 : 16);
    c->filtered = step ? c->filtered + step : target;
    int distance = c->filtered - c->digit * DIGIT;
    if (distance >= DEADBAND || distance <= -DEADBAND)
        c->digit = (c->filtered + (c->filtered < 0 ? -DIGIT / 2 : DIGIT / 2)) / DIGIT;
    return false;
}

/* One clock for both rows. A clear cancels the bright phase immediately.
 * Even a fast re-entry must wait for the rest of the 500 ms period.
 * Rebase each period so late scans cannot cause catch-up flashes. */
static bool pulse(Monitor *m, uint32_t ms, bool eligible)
{
    if (ms - m->pulse_start >= PERIOD_MS)
        m->period_active = false;
    if (eligible && !m->period_active) {
        m->pulse_start = ms;
        m->period_active = m->pulse_on = true;
    }
    if (!eligible || ms - m->pulse_start >= PULSE_MS)
        m->pulse_on = false;
    return m->pulse_on;
}

View monitor_step(Monitor *m, const Burst *burst, uint32_t ms)
{
    const Reading *r = &burst->reading;
    bool restart = !m->started || ms - m->last >= 2 * SCAN_MS;
    m->last = ms;
    m->started = true;
    bool pressure_urgent = update(&m->pressure, ms, restart, r->pressure_cbar,
                                  r->bar_tenths, burst->pressure_min_cbar, true);

    /* The NTC has a slow thermal response. A discontinuity can indicate
     * contact loss. Never hide a valid HOT reading on this heuristic. */
    int temp = r->temperature_decic;
    bool adjacent = !restart && m->last_temperature_decic != INVALID_DECIC;
    bool spread = burst->temperature_max_decic - burst->temperature_min_decic >= STEP_DECIC;
    bool falling = adjacent && m->last_temperature_decic - temp >= STEP_DECIC;
    bool rising = adjacent && temp - m->last_temperature_decic >= STEP_DECIC;
    bool step = temp != INVALID_DECIC && (spread || falling || rising);
    m->last_temperature_decic = temp;
    if (step && (spread || falling) && burst->temperature_max_decic < HOT_DECIC)
        temp = INVALID_DECIC;
    bool temperature_urgent = update(&m->temperature, ms, restart, temp, r->celsius,
                                     burst->temperature_max_decic, false);

    View v = {
        .bar_tenths = m->pressure.digit, .celsius = m->temperature.digit,
        .pressure = alert(&m->pressure, SCREEN_LOW),
        .temperature = alert(&m->temperature, SCREEN_HOT),
        .temperature_step = step, .urgent = pressure_urgent || temperature_urgent
    };
    /* Key-on zero gets a steady LOW immediately. Pressure above the
     * advisory arms the pulse for a later drop. This cannot detect RPM. */
    if (v.pressure == SCREEN_NONE)
        m->pressure_seen = true;
    v.inverted = pulse(m, ms, v.pressure == SCREEN_FAULT ||
                       (v.pressure == SCREEN_LOW && m->pressure_seen) ||
                       v.temperature != SCREEN_NONE);
    return v;
}
