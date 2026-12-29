#ifndef OIL_LINK_MONITOR_H
#define OIL_LINK_MONITOR_H

#include "burst.h"
#include "screen.h"

/* Provisional F1-port display advisories. See WARNINGS.md for evidence
 * and limits. U4 has no engine speed input or switch control. */
enum {
    SCAN_MS = 20,
    LOW_CBAR = 180, LOW_CLEAR_CBAR = 200,
    HOT_DECIC = 1150, HOT_CLEAR_DECIC = 1100
};

typedef struct {
    int bar_tenths, celsius;
    enum ScreenAlert pressure, temperature;
    bool inverted, urgent, temperature_step;
} View;

typedef struct {
    int filtered, digit;
    uint32_t since, resumed;
    bool warning, fault, timing, probation;
} Channel;

/* Zero-initialize once at boot. No sample history. */
typedef struct {
    Channel pressure, temperature;
    uint32_t last, pulse_start;
    int last_temperature_decic;
    bool started, pressure_seen, period_active, pulse_on;
} Monitor;

View monitor_step(Monitor *monitor, const Burst *burst, uint32_t ms);

#endif
