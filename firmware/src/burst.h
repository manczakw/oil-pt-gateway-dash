#ifndef OIL_LINK_BURST_H
#define OIL_LINK_BURST_H

#include "measure.h"

enum { BURST_ROUNDS = 4 };

typedef struct {
    Reading reading;
    int pressure_min_cbar, pressure_max_cbar;
    int temperature_min_decic, temperature_max_decic;
} Burst;

/* Four consecutive IN0, IN6, IN2, IN11, IN13 rounds. No SPI between them. */
Burst measure_burst(const Sample samples[BURST_ROUNDS], uint32_t now_ms,
                    uint16_t vref_cal, const Calibration *cal);

#endif
