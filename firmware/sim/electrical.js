"use strict";

// Synthetic inputs at J2. Time in ms, voltage in mV, pressure in bar.
// Each event is a complete new state relative to the scenario defaults.
// RC tails from the preceding event have settled before each subsequent edge.
const experiments = [
    {
        name: "Excitation step", adjustable: true, p: 1.84, v: 4800,
        events: [[998.4, { v: 5200 }], [3000, { v: 5200, p: 2.2 }]],
        note: "4.80 → 5.20 V at fixed pressure. Different filter delays can trigger LOW. Pressure rises at 3 s to test clearing."
    },
    {
        name: "Supply ripple", adjustable: true, p: 1.84, ripple: 127,
        note: "A 127 Hz sine wave swings between 4.80 and 5.20 V. The 50 Hz scans see different phases of the filtered signals."
    },
    {
        name: "Ground offset", hot: true, g: 9, events: [[1000, { g: 0 }]],
        note: "A 9 mV return offset makes the NTC appear cooler. Remove it at 1 s while the oil stays at 120 °C."
    },
    {
        name: "Harness losses", hot: true, g: 9, feed: 14, wire: 0.6, loss: 1.2,
        events: [[1000, { v: 4760 }], [2500, {}]],
        note: "Sensor supply falls to 4.737 V even though J2 reads 4.760 V. The wire drops also hide HOT in this nominal build."
    },
    {
        name: "Divider tolerance", corner: true, p: 2.3,
        events: [[980, { p: 1.85 }], [2500, {}]],
        note: "Opposing 1% resistor errors lower the reconstructed pressure. The real pressure stays above 1.80 bar throughout."
    },
    {
        name: "Loose NTC", temperature: true,
        events: [[970, { open: true }], [1100, {}], [1300, { open: true }], [1440, {}]],
        note: "Two openings charge C11 toward 2.50 V. Watch the firmware reject the jump and wait for stable readings."
    },
    {
        name: "ADC noise", p: 1.83, noise: true,
        events: [[2600, { p: 2.3 }]],
        note: "Repeatable bursts of up to ±7 ADC counts. LOW watches the lowest round, even if the mean stays above 1.80 bar."
    },
    {
        name: "Stuck signal", p: 5,
        events: [[1000, { p: 0, stuck: true }], [2800, { p: 0 }]],
        note: "Pressure falls to zero at 1 s. The stuck 2.50 V signal still looks like 5 bar. Reconnect at 2.8 s to expose the drop."
    },
    {
        name: "Cranking sag", p: 0,
        events: [[980, { battery: 6000, v: 4550, vdda: 3100 }],
                 [1580, { battery: 11000, p: 0.8 }], [2080, { p: 3.4 }]],
        note: "Imposed 6 V input, 4.55 V excitation and 3.10 V VDDA. The MCU keeps running in this example. Inspect shows all three rails."
    }
];

const filters = [
    { name: "Rev J · 470 / 100 nF", c9: 470, c34: 100 },
    { name: "Trial · 220 / 100 nF", c9: 220, c34: 100 },
    { name: "Trial · 470 / 200 nF", c9: 470, c34: 200 }
];

function settle(a, b, dt, tau) {
    return dt <= 0 ? a : b + (a - b) * Math.exp(-dt / tau);
}

function circuit(test, filter = filters[0], lag = 0) {
    const { c9, c34 } = filter;
    const r54 = test.corner ? 10.1 : 10, r3 = test.corner ? 9.9 : 10;
    const r72 = test.corner ? 29.7 : 30, r73 = test.corner ? 20.2 : 20;
    const dp = r3 / (r54 + r3), de = r73 / (r72 + r73);
    const tp = r54 * dp * c9 / 1000, te = r72 * de * c34 / 1000;
    const temperature = Boolean(test.hot || test.temperature);

    function state(at, overrides) {
        const s = { p: 3.4, v: 5000, battery: 14400, vdda: 3300, g: 0,
            feed: 0, loss: 0, wire: 0, ...test, ...overrides };
        const r = (s.hot ? 113.3 : 186.6) + s.wire; // Bosch 120 and 100 °C
        s.at = at;
        s.ratio = 0.1 + 0.08 * s.p;
        s.signal = s.stuck ? 2500 : (s.v - s.feed - s.g) * s.ratio + s.g - s.loss;
        s.ntc = s.open ? 2500 : s.g + (2500 - s.g) * r / (4700 + r);
        s.tn = (10000 + (s.open ? 4700 : 4700 * r / (4700 + r))) * 0.00047;
        return s;
    }

    const states = [state(-Infinity, {})];
    for (const [at, changes] of test.events || []) states.push(state(at, changes));
    const omega = 2 * Math.PI * (test.ripple || 0) / 1000;
    function ripple(ms, tau) {
        const k = omega * tau;
        return omega ? 200 * Math.sin(omega * ms - Math.atan(k)) / Math.sqrt(1 + k * k) : 0;
    }

    function analog(ms) {
        let i = states.length - 1;
        while (states[i].at > ms) --i;
        const b = states[i], a = states[i ? i - 1 : 0], dt = ms - b.at;
        return {
            p: b.p, v: b.v + ripple(ms, 0), vdda: b.vdda,
            in0: dp * (settle(a.signal, b.signal, dt - lag, tp) + b.ratio * ripple(ms - lag, tp)),
            in6: de * (settle(a.v, b.v, dt, te) + ripple(ms, te)),
            in2: settle(a.ntc, b.ntc, dt, b.tn),
            in11: settle(a.battery, b.battery, dt, 470 / 110) / 11
        };
    }

    function sample(ms) {
        const first = analog(ms), codes = [];
        const inputs = [Math.round(first.p * 100), test.hot ? 1200 : 1000, Math.round(first.v), 0];
        let seed = (0x1234abcd ^ Math.round(ms * 1000)) >>> 0;
        function adc(value, ref) {
            seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
            const noise = test.noise && ms >= 1000 && ms < 2200 ? seed % 15 - 7 : 0;
            return Math.max(0, Math.min(4095, Math.round(4095 * value / ref) + noise));
        }
        // End of each acquisition aperture, ignoring software scheduling.
        for (let round = 0; round < 4; ++round) {
            const t = ms + round * 0.112 + 0.020;
            for (const [i, name] of ["in0", "in6", "in2", "in11", "vref"].entries()) {
                const a = analog(t + i * 0.0224);
                const mv = i === 4 ? 1650 * 3000 / 4095 : a[name];
                codes.push(adc(mv, a.vdda));
            }
        }
        return { inputs, codes };
    }
    // A sliding 10 ms window for the two in-band supply experiments.
    // Infer nominal bar at each possible IN0 sampling instant, *before*
    // quantization. IN6 is sampled 22.4 us later. Only the four actual
    // apertures in a burst can contribute to the dashboard's minimum.
    function pressureWindow(ms, low) {
        return Array.from({ length: 201 }, (_, i) => {
            const t = ms + (i - 40) * 0.05;
            const a = analog(t);
            const paired = 10 * a.in0 / analog(t + 0.0224).in6 - 1.25;
            return [a.p, paired, low, 10 * a.in0 / a.in6 - 1.25];
        });
    }
    return { duration: 4000, sample, analog, temperature, pressureWindow };
}

if (typeof module !== "undefined") module.exports = { experiments, filters, circuit };
