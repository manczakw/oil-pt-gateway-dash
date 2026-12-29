#include "board.h"
#include "display.h"
#include "frame.h"

#ifdef CALIBRATED
#include "calibration.h"
#else
static const Calibration calibration = NOMINAL_CALIBRATION;
#endif

enum PanelState { OFF, ACTIVE, FLAG_LOW, SPI_FAILED };
enum StopReason { STOP_NONE, STOP_WATCHDOG, STOP_ADC_INIT, STOP_ADC_ROUND, STOP_DEADLINE };

/* Inspect through J4 with the matching ELF. All fields are cleared at
 * startup. No signal here represents the hardware switch decision. */
volatile struct {
    uint32_t reset_csr, device_id, scans, missed_periods;
    uint16_t vref_cal, adc_factor;
    enum PanelState panel;
    Reading latest;
    Sample raw;
    View view;
    const char *version;
    const Calibration *cal;
    int pressure_min_cbar, pressure_max_cbar;
    int temperature_min_decic, temperature_max_decic;
    uint32_t acquisition_ms, frame_ms;
    uint32_t failed_round;
    enum StopReason stop_reason;
} bench;

static void stop_panel(enum PanelState reason)
{
    if (PANEL_MODE != PANEL_OFF)
        display_stop();
    bench.panel = reason;
}

static void invalidate(void)
{
    bench.raw = (Sample){0};
    bench.pressure_min_cbar = bench.pressure_max_cbar = INVALID_CBAR;
    bench.temperature_min_decic = bench.temperature_max_decic = INVALID_DECIC;
    bench.acquisition_ms = bench.frame_ms = 0;
    bench.latest = (Reading){
        .bar_tenths = INVALID_PRESSURE, .celsius = INVALID_TEMPERATURE,
        .pressure_cbar = INVALID_CBAR, .temperature_decic = INVALID_DECIC,
        .faults = FAULT_STALE
    };
    bench.view = (View){
        .bar_tenths = INVALID_PRESSURE, .celsius = INVALID_TEMPERATURE,
        .pressure = SCREEN_FAULT, .temperature = SCREEN_FAULT
    };
}

static _Noreturn void acquisition_failed(enum StopReason reason, unsigned round)
{
    drive(GPIOB, PB_ANALOG_EN, false);
    invalidate();
    bench.failed_round = round;
    bench.stop_reason = reason;
    stop_panel(OFF);
    /* Do not feed the watchdog or publish a partial pair. */
    for (;;)
        __WFI();
}

static void refresh(uint32_t start, unsigned faults, const View *view, uint32_t *last_frame)
{
    if (bench.panel != ACTIVE)
        return;
    if ((faults & FAULT_DISPLAY) || panel_fault()) {
        stop_panel(FLAG_LOW);
        return;
    }
    if (PANEL_MODE == PANEL_LIVE && frame_due(&bench.view, view, start - *last_frame)) {
        *last_frame = start;
        if (!display_update(view))
            stop_panel(panel_fault() ? FLAG_LOW : SPI_FAILED);
        else
            bench.frame_ms = millis() - start;
    }
}

int main(void)
{
    static Monitor monitor;
    board_init();
    invalidate();
    bench.version = "0.8.1";
    bench.cal = &calibration;
    bench.reset_csr = RCC->CSR;
    RCC->CSR |= RCC_CSR_RMVF;
    bench.device_id = DBG->IDCODE;
    bench.vref_cal = *(const volatile uint16_t *)0x1fff75aau;
    if (!watchdog_start())
        acquisition_failed(STOP_WATCHDOG, 0);

    /* One blink during supply settling. PB5 stays quiet during acquisition. */
    drive(GPIOB, PB_DBG, true);
    delay_ms(60);
    drive(GPIOB, PB_DBG, false);
    delay_ms(5);
    if (!adc_init())
        acquisition_failed(STOP_ADC_INIT, 0);
    bench.adc_factor = (uint16_t)ADC1->CALFACT;
    drive(GPIOB, PB_ANALOG_EN, true);
    delay_ms(50); /* Nominal filter settling, including C11 */
    (void)take_sensor_fault(); /* Discard PA1 transients from power-up. */

    if (PANEL_MODE != PANEL_OFF) {
        if (display_start())
            bench.panel = ACTIVE;
        else
            stop_panel(panel_fault() ? FLAG_LOW : SPI_FAILED);
    }

    /* Use elapsed times so the 32-bit tick may wrap. No catch-up bursts. */
    uint32_t last_scan = millis() - SCAN_MS;
    uint32_t last_frame = millis() - FRAME_MS;
    for (;;) {
        while (millis() - last_scan < SCAN_MS)
            __WFI();
        /* Stack scratch only. Keep the four pairs close in time and
         * leave SPI idle until all conversions have completed. */
        Sample samples[BURST_ROUNDS];
        for (unsigned i = 0; i < BURST_ROUNDS; ++i)
            if (!adc_sample(&samples[i]))
                acquisition_failed(STOP_ADC_ROUND, i + 1);
        uint32_t elapsed = samples[0].ms - last_scan;
        bench.missed_periods += elapsed / SCAN_MS - 1u;
        last_scan = samples[0].ms;

        Burst burst = measure_burst(samples, millis(), bench.vref_cal, &calibration);
        View view = monitor_step(&monitor, &burst, last_scan);
        bench.acquisition_ms = millis() - last_scan;
        if (bench.acquisition_ms >= SCAN_MS)
            acquisition_failed(STOP_DEADLINE, 0);
        refresh(last_scan, burst.reading.faults, &view, &last_frame);
        bench.raw = samples[BURST_ROUNDS - 1];
        bench.latest = burst.reading;
        bench.pressure_min_cbar = burst.pressure_min_cbar;
        bench.pressure_max_cbar = burst.pressure_max_cbar;
        bench.temperature_min_decic = burst.temperature_min_decic;
        bench.temperature_max_decic = burst.temperature_max_decic;
        bench.view = view;
        bench.scans++;
        /* Feed on complete scans even if an external sensor reports a fault. */
        IWDG->KR = 0xaaaa;
    }
}
