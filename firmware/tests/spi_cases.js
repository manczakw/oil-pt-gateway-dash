"use strict";

// Both images see identical bursts and redraws. Copy both frames before
// the simulator reuses the buffers on the next scan.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { simulator } = require("../sim/replay.js");
const { circuit, experiments } = require("../sim/electrical.js");
const sim = simulator(fs.readFileSync("build/simulator.wasm", "base64"));
const w = sim.wasm;
assert.equal(sim.scan, 20);
assert.equal(experiments.length, 9);
const flashed = new Set();

const cases = experiments.map(test => {
    sim.reset();
    const model = circuit(test);
    const bursts = [], frames = { dashboard: [], "dashboard-edge": [] };
    const steady = new Map(), pulses = [];
    for (let ms = 0; ms <= model.duration; ms += sim.scan) {
        const sample = model.sample(ms);
        sim.feed(sample);
        bursts.push({
            codes: sample.codes,
            reading: [w.sim_flags(), w.sim_pressure_cbar(), w.sim_temperature_decic()]
        });
        if (w.sim_frame_age_ms() !== 0) continue;
        const edge = Buffer.from(sim.edgePixels), flash = Buffer.from(sim.pixels);
        frames.dashboard.push([bursts.length, flash.toString("base64")]);
        frames["dashboard-edge"].push([bursts.length, edge.toString("base64")]);
        const p = w.sim_p_alert(), t = w.sim_t_alert();
        const key = [p, t, w.sim_pressure(), w.sim_temperature()].join(",");
        if (w.sim_inverted()) {
            assert.notDeepEqual(flash, edge);
            if (p) flashed.add(p);
            if (t) flashed.add(t);
            pulses.push({ key, badges: [p, t].join(","), edge, flash });
        } else {
            assert.deepEqual(flash, edge);
            steady.set(key, edge);
        }
    }
    // At fixed readings, compute which pixels the border and badge pulse
    // changes. Remove that overlay from the edge image for moving readings
    // that only appear during a pulse. The full-flash image never contributes
    // to the reference, and all 8192 pixels must complement it.
    const masks = new Map();
    for (const { key, badges, edge } of pulses) {
        const fixed = steady.get(key);
        if (fixed) masks.set(badges, edge.map((byte, i) => byte ^ fixed[i]));
    }
    for (const { key, badges, edge, flash } of pulses) {
        const mask = masks.get(badges);
        assert.ok(mask, test.name + " missing reference for " + badges);
        const outline = edge.map((byte, i) => byte ^ mask[i]);
        if (steady.has(key)) assert.deepEqual(outline, steady.get(key));
        for (let i = 0; i < 1024; ++i)
            assert.equal(flash[i] ^ outline[i], 255, test.name + " byte " + i);
    }
    return { name: test.name, bursts, frames };
});

assert.deepEqual(flashed, new Set([1, 2, 3])); // SCREEN_LOW, SCREEN_HOT, SCREEN_FAULT
process.stdout.write(JSON.stringify(cases));
