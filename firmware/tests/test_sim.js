"use strict";

// No npm dependencies. Exercise the exact executable embedded in the offline file.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { scenarios, simulator, renderPixels } = require("../sim/replay.js");
const page = fs.readFileSync("build/simulator.html", "utf8");
assert(!page.includes("{{"));
const base64 = fs.readFileSync("build/simulator.wasm", "base64");
assert(page.includes('simulator("' + base64 + '")'));
const sim = simulator(base64);
const { scan, pixels, edgePixels, wasm } = sim;
assert.equal(scan, 20);

// Repack the canvas from top to bottom and compare with native screen CRCs.
function checkImage(reference, image = pixels) {
    const rgba = new Uint8ClampedArray(128 * 64 * 4);
    renderPixels(image, rgba);
    let crc = -1;
    for (let i = 0; i < image.length; ++i) {
        let column = 0;
        for (let bit = 7; bit >= 0; --bit) {
            const pos = (Math.floor(i / 128) * 1024 + bit * 128 + i % 128) * 4;
            column = 2 * column + Number(rgba[pos] > 128);
        }
        assert.equal(column, image[i]);
        crc ^= column;
        for (let k = 0; k < 8; ++k)
            crc = (crc >>> 1) ^ ((crc & 1) ? 0xedb88320 : 0);
    }
    assert.equal(~crc >>> 0, reference);
}

sim.step([340, 980, 5000, 0]);
checkImage(0xde2f5a60);
for (let t = 0; t < 5000; t += scan) {
    sim.step([110, 1380, 5000, 0]);
    if (t % 500 === 0) {
        checkImage(0x5a46c0e8, edgePixels);
        checkImage(0xe0a88df2);
    }
    if (t % 500 === 240) {
        checkImage(0xb727dd28);
        assert.deepEqual(edgePixels, pixels);
    }
}
sim.reset();
sim.step([340, 980, 5000, 4]);
checkImage(0x22987e11, edgePixels);
checkImage(0x9876330b);

const expected = {
    "Pressure loss": [[1200, 4540]],
    "Overheating": [[1700, 7060]],
    "Combined warnings": [[1200, 5480]],
    "Sensor faults": [[1000, 2600], [3400, 5000], [5800, 7400]],
    "Supply sweep": [[2420, 4500]],
    "Cold start": [[0, 1920]],
    "Normal drive": [],
    "Rounding": [[2000, 4940]]
};

assert.equal(scenarios.length, Object.keys(expected).length);
let scans = 0;
for (const { name, points } of scenarios) {
    const spans = sim.intervals(points);
    assert.deepEqual(spans, expected[name], name);
    const end = points.at(-1)[0];
    const frames = [];
    for (let ms = 0; ms <= end; ms += scan) {
        sim.seek(points, ms);
        const bright = name !== "Cold start" && spans.some(([start, stop]) =>
            ms >= start && ms < stop && (ms - start) % 500 < 240);
        assert.equal(Boolean(wasm.sim_inverted()), bright, name + " at " + ms);
        if (bright) assert.notDeepEqual(pixels, edgePixels);
        else assert.deepEqual(pixels, edgePixels);
        if (name === "Supply sweep") {
            assert.equal(wasm.sim_temperature(), 98);
            if (!wasm.sim_p_alert()) assert.equal(wasm.sim_pressure(), 34);
        }
        frames.push([edgePixels.slice(), pixels.slice()]);
        scans++;
    }
    // Alternate directions across every polarity edge and warning clear.
    for (const [start, stop] of spans) {
        const times = [stop, start, stop - scan];
        for (let t = start; t < stop; t += 500)
            times.push(t + 240, t, t + 220);
        for (const ms of times) {
            sim.seek(points, ms);
            assert.deepEqual([edgePixels, pixels], frames[ms / scan], name + " at " + ms);
        }
    }
}

// Crossing without changing the displayed numbers. The flash must
// complement both numbers while the edge comparison keeps them white.
const rounding = scenarios.find(s => s.name === "Rounding").points;
sim.reset();
sim.seek(rounding, 1980);
const before = [edgePixels.slice(), pixels.slice()];
assert.deepEqual([wasm.sim_pressure_cbar(), wasm.sim_temperature_decic()], [184, 1145]);
sim.seek(rounding, 2000);
const after = [edgePixels.slice(), pixels.slice()];
assert.deepEqual([wasm.sim_pressure_cbar(), wasm.sim_temperature_decic()], [180, 1151]);
assert.equal(sim.time, 2000);
assert.deepEqual(pixels, after[1]);
assert.notDeepEqual(after[0], after[1]);
assert.deepEqual(before[0], before[1]);
for (let y = 0; y < 64; ++y) {
    for (let x = 62; x <= 106; ++x) {
        if (y % 32 >= 21) continue;
        const i = 128 * (y >> 3) + x, bit = 1 << (y & 7);
        assert.equal((before[0][i] ^ after[0][i]) & bit, 0);
        assert.equal((before[1][i] ^ after[1][i]) & bit, bit);
    }
}
sim.seek(rounding, 2240);
assert.deepEqual(pixels, edgePixels);
assert.deepEqual(pixels, after[1].map(byte => byte ^ 255));
console.log("WebAssembly, canvas and seek checks passed for " + scans + " scans");
