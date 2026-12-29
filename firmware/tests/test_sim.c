#include "core.h"
#include "monitor.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

/* The displayed values and canvas hold the last transmitted frame.
 * The sensor inspector continues to advance between ordinary redraws. */
static void check_frame(int pressure, int temperature, int p_alert, int t_alert, bool inverted)
{
    assert(sim_pressure() == pressure && sim_temperature() == temperature);
    assert(sim_p_alert() == p_alert && sim_t_alert() == t_alert);
    assert(sim_inverted() == inverted);
    uint8_t expected[1024];
    screen_draw(expected, pressure, temperature);
    screen_alerts(expected, p_alert, t_alert, inverted);
    assert(memcmp(sim_pixels(), expected, sizeof expected) == 0);
}

static void check_cadence(void)
{
    sim_reset();
    sim_step(340, 980, 5000, 0);
    check_frame(34, 98, SCREEN_NONE, SCREEN_NONE, false);
    assert(sim_frame_age_ms() == 0);
    for (int ms = SCAN_MS; ms < 100; ms += SCAN_MS) {
        sim_step(500, 980, 5000, 0);
        check_frame(34, 98, SCREEN_NONE, SCREEN_NONE, false);
        assert(sim_pressure_cbar() == 500 && sim_normalized_mv() == 2500);
        assert(sim_frame_age_ms() == ms);
    }
    sim_step(500, 980, 5000, 0);
    check_frame(46, 98, SCREEN_NONE, SCREEN_NONE, false);
    assert(sim_frame_age_ms() == 0);
    /* A large fall redraws immediately even above LOW. */
    sim_step(300, 980, 5000, 0);
    check_frame(30, 98, SCREEN_NONE, SCREEN_NONE, false);
    assert(sim_frame_age_ms() == 0);
}

static void check_warnings(void)
{
    sim_reset();
    sim_step(0, 200, 5000, 0);
    check_frame(0, 20, SCREEN_LOW, SCREEN_NONE, false);
    for (int ms = 0; ms < 500; ms += SCAN_MS) {
        sim_step(340, 200, 5000, 0);
        assert(sim_p_alert() == SCREEN_LOW && !sim_inverted());
    }
    sim_step(340, 200, 5000, 0);
    check_frame(34, 20, SCREEN_NONE, SCREEN_NONE, false);

    /* After pressure has been established both badges pulse together. */
    for (int ms = 0; ms <= 5000; ms += SCAN_MS) {
        sim_step(110, 1200, 5000, 0);
        assert(sim_temperature_step() == (ms == 0));
        bool inverted = ms % 500 < 240;
        check_frame(11, 120, SCREEN_LOW, SCREEN_HOT, inverted);
    }

    /* A large downward step is an ERR in the monitor despite a valid ADC reading. */
    sim_step(110, 200, 5000, 0);
    assert(sim_temperature_step() && sim_t_alert() == SCREEN_FAULT);
    assert(sim_temperature_decic() == 200 && sim_flags() == 0);
}

static void check_inputs(void)
{
    /* Rounded digits can look identical on either side of a threshold.
     * The badges follow the higher-resolution ADC-derived measurements. */
    sim_reset();
    sim_step(184, 1146, 5000, 0);
    check_frame(18, 115, SCREEN_NONE, SCREEN_NONE, false);
    assert(sim_pressure_cbar() == 184 && sim_temperature_decic() == 1145);
    assert(sim_adc_ntc() == 83 && sim_ntc_deciohm() == 1292);
    sim_step(180, 1150, 5000, 0);
    check_frame(18, 115, SCREEN_LOW, SCREEN_HOT, true);
    assert(sim_pressure_cbar() == 180 && sim_temperature_decic() == 1151);
    assert(sim_adc_ntc() == 82 && sim_ntc_deciohm() == 1276);

    for (int mv = 4600; mv <= 5400; mv += 200) {
        sim_reset();
        sim_step(340, 980, mv, 0);
        /* 3.40 bar gives 1.86 V at 5 V. IN0 sees half, IN6 sees 40% of supply.
         * The independently biased NTC stays at 125 counts (197.3 ohms). */
        assert(sim_adc_pressure() == (int)(0.5 + 4095 * 0.186 * mv / 3300));
        assert(sim_adc_excitation() == (int)(0.5 + 4095 * 0.4 * mv / 3300));
        assert(sim_adc_ntc() == 125 && sim_ntc_deciohm() == 1973);
        if (mv == 4600 || mv == 5400) {
            check_frame(INVALID_PRESSURE, 98, SCREEN_FAULT, SCREEN_NONE, true);
            assert(sim_flags() == FAULT_EXCITATION && sim_sensor_mv() == 0);
            assert(sim_pressure_cbar() == INVALID_CBAR && sim_normalized_mv() == 0);
        } else {
            check_frame(34, 98, SCREEN_NONE, SCREEN_NONE, false);
            assert(sim_flags() == 0 && sim_normalized_mv() == 1860);
            assert(sim_sensor_mv() == (int)(0.5 + sim_adc_excitation() * 8250.0 / 4095));
        }
    }

    /* Open pressure wire, open NTC, both wires, sensor fault pin. */
    for (int fault = 1; fault <= 4; ++fault) {
        sim_reset();
        sim_step(340, 980, 5000, fault);
        bool p = fault != 2, t = fault != 1;
        int flags = (p ? FAULT_PRESSURE : 0) | (t ? FAULT_NTC : 0);
        assert(sim_adc_pressure() == ((fault & 1) ? 0 : 1154));
        assert(sim_adc_ntc() == ((fault & 2) ? 3102 : 125));
        assert(sim_flags() == (fault == 4 ? FAULT_SENSOR : flags));
        assert(sim_pressure_cbar() == (p ? INVALID_CBAR : 340));
        assert(sim_temperature_decic() == (t ? INVALID_DECIC : 979));
        assert(sim_normalized_mv() == (p ? 0 : 1860) && sim_ntc_deciohm() == (t ? 0 : 1973));
        check_frame(p ? INVALID_PRESSURE : 34, t ? INVALID_TEMPERATURE : 98,
                    p ? SCREEN_FAULT : SCREEN_NONE, t ? SCREEN_FAULT : SCREEN_NONE, true);
        for (int ms = 0; ms < 400; ms += SCAN_MS) {
            sim_step(340, 980, 5000, 0);
            assert(sim_flags() == 0 && sim_temperature_decic() == 979 && sim_pressure_cbar() == 340);
            assert((sim_p_alert() == SCREEN_FAULT) == p);
            assert((sim_t_alert() == SCREEN_FAULT) == t);
        }
        sim_step(340, 980, 5000, 0);
        check_frame(34, 98, SCREEN_NONE, SCREEN_NONE, false);
    }
}

int main(void)
{
    assert(sim_scan_ms() == SCAN_MS);
    check_cadence();
    check_warnings();
    check_inputs();
    /* Replay after a fault must start with the same timing and pixels. */
    check_warnings();
    puts("Simulator tests passed");
    return 0;
}
