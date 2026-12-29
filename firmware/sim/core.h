#ifndef OIL_LINK_SIM_H
#define OIL_LINK_SIM_H

#include <stdint.h>

/* Each step advances one acquisition. Fault bits 1, 2 and 4 disconnect
 * the pressure signal, open the NTC and assert PA1 respectively. */
void sim_reset(void);
void sim_step(int pressure_cbar, int temperature_decic, int supply_mv, int faults);
int sim_scan_ms(void);

/* Write four rows of IN0, IN6, IN2, IN11, IN13 before sim_feed(). */
uint16_t *sim_codes(void);
void sim_feed(void);
int sim_low_cbar(void);
int sim_min_cbar(void);
int sim_max_decic(void);
int sim_input_mv(void);
int sim_vdda_mv(void);

/* Edge comparison and full dashboard. Both buffers use
 * the same digits, badge state and redraw timing. */
uint8_t *sim_pixels(void);
uint8_t *sim_edge_pixels(void);
int sim_pressure(void);     /* tenths of a bar */
int sim_temperature(void);  /* whole degrees Celsius */
int sim_p_alert(void);
int sim_t_alert(void);
int sim_inverted(void);
int sim_frame_age_ms(void); /* latest scan time minus last redraw time */

/* Latest acquisition, even between redraws. ADC getters are 12-bit codes.
 * The converted readings precede display smoothing and fault recovery. */
int sim_adc_pressure(void);
int sim_adc_excitation(void);
int sim_adc_ntc(void);
int sim_pressure_cbar(void);      /* -1 if invalid */
int sim_temperature_decic(void);  /* -1000 if invalid */
int sim_normalized_mv(void);      /* 5 V equivalent, 0 if invalid */
int sim_ntc_deciohm(void);        /* 0 if invalid */
int sim_sensor_mv(void);          /* estimated excitation, 0 if invalid */
int sim_flags(void);              /* enum MeasurementFault bit mask */
int sim_temperature_step(void);   /* monitor discontinuity detector */

#endif
