/* Settled inputs and raw ADC bursts for the desktop simulator. The firmware
 * still converts ADC codes, qualifies warnings and draws every pixel. */
#include "core.h"
#include "frame.h"

enum { PRESSURE_OPEN = 1, NTC_OPEN = 2, SENSOR_FAULT = 4 };
static const Calibration cal = NOMINAL_CALIBRATION;
static Monitor monitor;
static Sample sample;
static Reading latest;
static int minimum, maximum;
static uint16_t codes[BURST_ROUNDS][5];
static View previous, drawn;
static uint32_t now, last_frame;
static uint8_t pixels[1024], edge_pixels[1024];

/* Quantize numerator / denominator mV at the nominal 3.3 V ADC rail. */
static uint16_t adc(uint64_t numerator, unsigned denominator)
{
    unsigned scale = 3300u * denominator;
    return (uint16_t)((4095u * numerator + scale / 2u) / scale);
}

/* First resistance giving a temperature at or below the request. Invert the
 * firmware's monotone Bosch curve over 58.1 to 44,864 ohms. */
static unsigned first_resistance(int decic)
{
    unsigned lo = 581, hi = 448640 + 1;
    while (lo < hi) {
        unsigned mid = (lo + hi) / 2;
        Reading r;
        ntc_temperature(mid, &r);
        if (r.temperature_decic > decic)
            lo = mid + 1;
        else
            hi = mid;
    }
    return lo;
}

static uint16_t ntc_code(int decic)
{
    /* Center the resistance interval that rounds to this tenth of a degree. */
    unsigned r = (first_resistance(decic) + first_resistance(decic - 1) - 1) / 2;
    return adc(cal.bias_mv * r, 10u * cal.pullup_ohm + r);
}

void sim_reset(void)
{
    monitor = (Monitor){0};
    sample = (Sample){0};
    minimum = INVALID_CBAR;
    maximum = INVALID_DECIC;
    latest = (Reading){
        .pressure_cbar = INVALID_CBAR, .temperature_decic = INVALID_DECIC,
        .faults = FAULT_STALE
    };
    drawn = previous = (View){
        .bar_tenths = INVALID_PRESSURE, .celsius = INVALID_TEMPERATURE,
        .pressure = SCREEN_FAULT, .temperature = SCREEN_FAULT
    };
    now = 0;
    last_frame = now - FRAME_MS;
    for (unsigned i = 0; i < sizeof pixels; ++i)
        pixels[i] = edge_pixels[i] = 0;
}

static void process(const Sample samples[BURST_ROUNDS])
{
    sample = samples[BURST_ROUNDS - 1];
    Burst burst = measure_burst(samples, now, 1650, &cal);
    latest = burst.reading;
    minimum = burst.pressure_min_cbar;
    maximum = burst.temperature_max_decic;
    View next = monitor_step(&monitor, &burst, now);
    if (frame_due(&previous, &next, now - last_frame)) {
        screen_draw(pixels, next.bar_tenths, next.celsius);
        /* The desktop comparison shares the dashboard's exact base frame. */
        for (unsigned i = 0; i < sizeof pixels; ++i)
            edge_pixels[i] = pixels[i];
        screen_edges(edge_pixels, next.pressure, next.temperature, next.inverted);
        screen_alerts(pixels, next.pressure, next.temperature, next.inverted);
        drawn = next;
        last_frame = now;
    }
    previous = next;
    now += SCAN_MS;
}

/* Desktop-only inputs, one burst in acquisition order. */
uint16_t *sim_codes(void) { return codes[0]; }

void sim_feed(void)
{
    Sample samples[BURST_ROUNDS];
    for (unsigned i = 0; i < BURST_ROUNDS; ++i) {
        samples[i] = (Sample){
            .ms = now, .pressure = codes[i][0], .excitation = codes[i][1],
            .ntc = codes[i][2], .input = codes[i][3], .vref = codes[i][4]
        };
    }
    process(samples);
}

/* UI ranges are 0..1000 cbar, -400..1500 deci°C and 4500..5500 mV.
 * The first call after reset is the first scan after panel startup. */
void sim_step(int pressure_cbar, int temperature_decic, int supply_mv, int faults)
{
    /* Scale the 5 V pressure output by excitation, then divide by two.
     * IN6 sees 2/5 of excitation. The NTC has a separate 2.5 V bias. */
    unsigned at_5v = 500 + 4 * pressure_cbar;
    sample = (Sample){
        .ms = now,
        .pressure = faults & PRESSURE_OPEN ? 0 : adc(at_5v * supply_mv, 10000),
        .excitation = adc(2 * supply_mv, 5),
        .ntc = faults & NTC_OPEN ? adc(cal.bias_mv, 1) : ntc_code(temperature_decic),
        .input = adc(14400, 11),
        .vref = 1500, /* Synthetic factory count 1650 at 3 V. */
        .sensor_fault = (faults & SENSOR_FAULT) != 0
    };
    Sample samples[BURST_ROUNDS];
    for (unsigned i = 0; i < BURST_ROUNDS; ++i)
        samples[i] = sample;

    process(samples);
}

uint8_t *sim_edge_pixels(void) { return edge_pixels; }
uint8_t *sim_pixels(void) { return pixels; }
int sim_pressure(void) { return drawn.bar_tenths; }
int sim_temperature(void) { return drawn.celsius; }
int sim_p_alert(void) { return drawn.pressure; }
int sim_t_alert(void) { return drawn.temperature; }
int sim_inverted(void) { return drawn.inverted; }
int sim_scan_ms(void) { return SCAN_MS; }
int sim_frame_age_ms(void) { return monitor.started ? sample.ms - last_frame : 0; }
int sim_adc_pressure(void) { return sample.pressure; }
int sim_adc_excitation(void) { return sample.excitation; }
int sim_adc_ntc(void) { return sample.ntc; }
int sim_pressure_cbar(void) { return latest.pressure_cbar; }
int sim_temperature_decic(void) { return latest.temperature_decic; }
int sim_normalized_mv(void) { return latest.pressure_5v_mv; }
int sim_ntc_deciohm(void) { return latest.ntc_deciohm; }
int sim_sensor_mv(void) { return latest.sensor_mv; }
int sim_flags(void) { return latest.faults; }
int sim_temperature_step(void) { return previous.temperature_step; }
int sim_low_cbar(void) { return LOW_CBAR; }
int sim_min_cbar(void) { return minimum; }
int sim_max_decic(void) { return maximum; }
int sim_input_mv(void) { return latest.input_mv; }
int sim_vdda_mv(void) { return latest.vdda_mv; }
