#ifndef OIL_LINK_BOARD_H
#define OIL_LINK_BOARD_H

#include "measure.h"
#include "stm32g031xx.h"

enum { PANEL_OFF, PANEL_CORNERS, PANEL_LIVE };
_Static_assert(PANEL_MODE >= PANEL_OFF && PANEL_MODE <= PANEL_LIVE, "Unknown OLED mode");

/* Only these pins are owned by the application. Do not write whole ports. */
enum {
    PA_PRESS = 0, PA_SENSOR_FAULT = 1, PA_NTC = 2, PA_PANEL_EN = 3,
    PA_CS = 4, PA_SCK = 5, PA_EXC = 6, PA_MOSI = 7, PA_PANEL_FAULT = 8,
    PB_DC = 1, PB_ANALOG_EN = 4, PB_DBG = 5, PB_INPUT = 7,
    PC_RESET = 6
};
enum { INPUT, OUTPUT, ALTERNATE, ANALOG };

static inline void pin_mode(GPIO_TypeDef *port, unsigned pin, unsigned mode)
{
    unsigned shift = 2u * pin;
    port->PUPDR &= ~(3u << shift);
    port->MODER = (port->MODER & ~(3u << shift)) | (mode << shift);
}

static inline void drive(GPIO_TypeDef *port, unsigned pin, bool high)
{
    port->BSRR = 1u << (pin + (high ? 0u : 16u));
}

bool panel_fault(void);
bool take_sensor_fault(void);
uint32_t millis(void);
void delay_ms(uint32_t duration);
void board_init(void);
bool watchdog_start(void);
bool adc_init(void);
bool adc_sample(Sample *sample);
#endif
