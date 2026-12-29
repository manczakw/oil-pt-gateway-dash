"use strict";

// Synthetic, settled inputs [ms, bar, °C, V = 5, fault bits = 0].
// Interpolate analog channels between knots. Switch faults on the exact scan.
const scenarios = [
    {
        name: "Pressure loss", icon: "drop", hint: "Sudden drop and recovery",
        points: [[0, 3.4, 98], [1180, 3.4, 98], [1200, 1.1, 98],
                 [2800, 1.1, 98], [3400, 1.9, 98], [4000, 1.9, 98],
                 [4300, 2.8, 98], [5200, 3.4, 98], [6000, 3.4, 98]]
    },
    {
        name: "Overheating", icon: "temp", hint: "Heat up and cool down",
        points: [[0, 3.2, 108], [1000, 3.2, 112], [3000, 2.8, 120],
                 [4400, 2.8, 120], [7000, 3.2, 108], [8000, 3.2, 108]]
    },
    {
        name: "Combined warnings", icon: "warning", hint: "LOW and HOT together",
        points: [[0, 3.4, 112], [1180, 3.4, 112], [1200, 1.1, 120],
                 [3200, 1.1, 120], [3800, 3.4, 120], [5200, 3.4, 108],
                 [6000, 3.4, 108]]
    },
    {
        name: "Sensor faults", icon: "plug", hint: "Pressure, NTC and both",
        points: [[0, 3.4, 98], [1000, 3.4, 98, 5, 1], [2200, 3.4, 98],
                 [3400, 3.4, 98, 5, 2], [4600, 3.4, 98],
                 [5800, 3.4, 98, 5, 4], [7000, 3.4, 98], [8000, 3.4, 98]]
    },
    {
        name: "Supply sweep", icon: "bolt", hint: "5 V compensation and sag",
        points: [[0, 3.4, 98], [1000, 3.4, 98, 5.2], [2200, 3.4, 98, 4.8],
                 [3000, 3.4, 98, 4.6], [3800, 3.4, 98, 4.6],
                 [4600, 3.4, 98], [6000, 3.4, 98]]
    },
    {
        name: "Cold start", icon: "start", hint: "Key-on and pressure build",
        points: [[0, 0, -5], [1200, 0, -5], [1800, 5.6, -5],
                 [3000, 4.8, -5], [5000, 4.4, -4]]
    },
    {
        name: "Normal drive", icon: "gauge", hint: "Idle, acceleration and cruise",
        points: [[0, 2.2, 94], [1200, 2.2, 94], [2800, 5.2, 96],
                 [4100, 4.8, 98], [5000, 3.4, 98], [6000, 3.4, 98],
                 [7400, 2.2, 98], [8000, 2.2, 98]]
    },
    {
        name: "Rounding", icon: "adjust", hint: "Same digits, different alerts",
        points: [[0, 1.84, 114.6], [1980, 1.84, 114.6], [2000, 1.8, 115],
                 [4000, 1.8, 115], [4600, 2.2, 108], [6000, 2.2, 108]]
    }
];

function inputsAt(points, ms) {
    const next = points.findIndex(row => row[0] > ms);
    const a = next === -1 ? points[points.length - 1] : points[next - 1];
    const b = next === -1 ? a : points[next];
    const fraction = a === b ? 0 : (ms - a[0]) / (b[0] - a[0]);
    const mix = (x, y, scale) => Math.round(scale * (x + (y - x) * fraction));
    return [mix(a[1], b[1], 100), mix(a[2], b[2], 10),
            mix(a[3] ?? 5, b[3] ?? 5, 1000), a[4] ?? 0];
}

function simulator(base64) {
    const bytes = Uint8Array.from(atob(base64), c => c.charCodeAt(0));
    const wasm = new WebAssembly.Instance(new WebAssembly.Module(bytes)).exports;
    const scan = wasm.sim_scan_ms();
    const pixels = new Uint8Array(wasm.memory.buffer, wasm.sim_pixels(), 1024);
    const edgePixels = new Uint8Array(wasm.memory.buffer, wasm.sim_edge_pixels(), 1024);
    const buffer = new Uint16Array(wasm.memory.buffer, wasm.sim_codes(), 20);
    let time, inputs;

    function reset() {
        wasm.sim_reset();
        time = -scan;
    }

    function step(sample) {
        inputs = sample;
        wasm.sim_step(...sample);
        time += scan;
    }

    function feed({ inputs: truth, codes }) {
        if (codes.length !== buffer.length) throw new RangeError("Expected 4 × 5 ADC codes");
        buffer.set(codes);
        inputs = truth;
        wasm.sim_feed();
        time += scan;
    }

    // Reconstruct from reset on a backwards seek. Never skip filter history.
    function seek(points, target) {
        if (time > target) reset();
        while (time + scan <= target) {
            if (points.sample) feed(points.sample(time + scan));
            else step(inputsAt(points, time + scan));
        }
    }

    // Derive the shaded warning intervals from the real decisions.
    function intervals(points) {
        const spans = [];
        const end = points.duration ?? points.at(-1)[0];
        reset();
        let start = null;
        for (let ms = 0; ms <= end; ms += scan) {
            seek(points, ms);
            if (wasm.sim_p_alert() || wasm.sim_t_alert()) {
                if (start === null) start = ms;
            } else if (start !== null) {
                spans.push([start, ms]);
                start = null;
            }
        }
        if (start !== null) spans.push([start, end]);
        reset();
        return spans;
    }

    reset();
    return { wasm, scan, pixels, edgePixels, reset, step, feed, seek, intervals,
             get time() { return time; }, get inputs() { return inputs; } };
}

// Visible CH1116 pages are column bytes with bit zero at the top.
function renderPixels(pages, rgba) {
    for (let y = 0; y < 64; ++y) {
        for (let x = 0; x < 128; ++x) {
            const on = pages[(y >> 3) * 128 + x] & (1 << (y & 7));
            const index = (y * 128 + x) * 4;
            rgba[index] = on ? 246 : 3;
            rgba[index + 1] = on ? 250 : 4;
            rgba[index + 2] = on ? 255 : 5;
            rgba[index + 3] = 255;
        }
    }
}

if (typeof module !== "undefined") module.exports = { scenarios, simulator, renderPixels };
