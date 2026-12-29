#ifndef OIL_LINK_MEASURE_H
#define OIL_LINK_MEASURE_H

#include <stdbool.h>
#include <stdint.h>

/* One complete quiet ADC scan. The two active-low inputs are decoded by the caller. */
typedef struct {
    uint32_t ms;
    uint16_t pressure, excitation, ntc, input, vref;
    bool sensor_fault, display_fault;
} Sample;

typedef struct {
    int bar_tenths, celsius;
    unsigned vdda_mv, excitation_mv, input_mv, faults;
    /* Rounded independently from the same scan, before display rounding. */
    int pressure_cbar, temperature_decic;
    /* SWD cross-checks, zero if the corresponding channel is invalid. */
    unsigned pressure_5v_mv, ntc_deciohm;
    /* Board excitation less configured feed and return drops. */
    unsigned sensor_mv;
} Reading;

typedef struct {
    /* Correct the nominal dividers. 10000 means unity. */
    uint16_t pressure_gain, excitation_gain;
    uint16_t bias_mv, pullup_ohm;
    /* Measured positive drops along the direction of current flow. */
    uint16_t feed_uv, return_uv, pressure_uv, ntc_lead_deciohm;
} Calibration;

#define NOMINAL_CALIBRATION { .pressure_gain = 10000, .excitation_gain = 10000, \
                              .bias_mv = 2500, .pullup_ohm = 4700 }

enum {
    INVALID_PRESSURE = -1,
    INVALID_TEMPERATURE = -100,
    INVALID_CBAR = -1,
    INVALID_DECIC = -1000,
    MEASURE_MAX_AGE_MS = 250
};

enum MeasurementFault {
    FAULT_STALE      = 1u << 0,
    FAULT_REFERENCE  = 1u << 1,
    FAULT_SENSOR     = 1u << 2,
    FAULT_DISPLAY    = 1u << 3,
    FAULT_EXCITATION = 1u << 4,
    FAULT_PRESSURE   = 1u << 5,
    FAULT_NTC        = 1u << 6,
    FAULT_INPUT      = 1u << 7,
    FAULT_CALIBRATION = 1u << 8
};

/* Unavailable voltages are zero. Faults identify the cause, so a sensor
 * fault can suppress both oil readings without setting individual faults. */
Reading measure(const Sample *sample, uint32_t now_ms, uint16_t vref_cal,
                const Calibration *cal);

/* Bosch curve conversion, with no extrapolation beyond its endpoints. */
void ntc_temperature(unsigned deciohm, Reading *result);

#endif
