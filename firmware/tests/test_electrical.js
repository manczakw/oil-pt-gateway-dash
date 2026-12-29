"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const { simulator } = require("../sim/replay.js");
const { experiments, circuit, filters } = require("../sim/electrical.js");
const sim = simulator(fs.readFileSync("build/simulator.wasm", "base64"));
const { wasm: w } = sim;
assert.equal(sim.scan, 20);

const spans = [
    [[1000, 3520]], [[120, 4000]], [[1020, 4000]], [], [[1000, 3020]],
    [[980, 1860]], [[1040, 3120]], [[2820, 4000]], [[0, 2600]]
];
assert.equal(spans.length, experiments.length);
for (const [i, test] of experiments.entries()) {
    const model = circuit(test);
    assert.deepEqual(sim.intervals(model), spans[i], test.name);
    const frames = [];
    for (let ms = 0; ms <= model.duration; ms += sim.scan) {
        const { codes } = model.sample(ms);
        assert.equal(codes.length, 20);
        for (const x of codes) assert(Number.isInteger(x) && x >= 0 && x <= 4095);
        sim.seek(model, ms);
        assert.equal(w.sim_adc_pressure(), codes[15]);
        assert.equal(w.sim_adc_excitation(), codes[16]);
        assert.equal(w.sim_adc_ntc(), codes[17]);
        frames.push(sim.pixels.slice());
    }
    for (const t of [1040, 1000, 2600, 0, 1020]) {
        sim.seek(model, t);
        assert.deepEqual(sim.pixels, frames[t / sim.scan]);
    }
}

// Check the physical model separately from the dashboard, including the
// pressure divider time constant and the skew between IN0 and IN6.
const step = circuit(experiments[0]);
assert(Math.abs(step.analog(998.4 + 2.35).in0 - 0.1236 * (5200 - 400 / Math.E)) < 1e-8);
assert(Math.abs(step.analog(998.4 + 1.2).in6 - 0.4 * (5200 - 400 / Math.E)) < 1e-8);
assert.equal(w.sim_low_cbar(), 180);
const zoom = step.pressureWindow(1000, w.sim_low_cbar() / 100);
assert.equal(zoom.length, 201);
assert(Math.abs(zoom[0][1] - 1.84) < 1e-8);
assert(zoom[40][1] < zoom[40][3] && zoom[40][3] < zoom[40][2]);
assert(zoom[200][1] > 1.83 && zoom[200][1] < 1.84);
const trial = circuit(experiments[0], filters[1]).pressureWindow(1000, 1.8);
assert(trial.every(row => row[1] > 1.8));
function at(i, time) {
    sim.reset();
    sim.seek(circuit(experiments[i]), time);
}
at(0, 1000);
assert.deepEqual([w.sim_min_cbar(), w.sim_p_alert(), w.sim_inverted()], [178, 1, 1]);
sim.seek(step, 1020);
assert.deepEqual([w.sim_pressure_cbar(), w.sim_p_alert()], [184, 1]);
at(3, 1500);
assert.deepEqual([w.sim_adc_ntc(), w.sim_temperature_decic(), w.sim_t_alert()], [84, 1140, 0]);
at(6, 1040);
assert(w.sim_min_cbar() <= 180 && w.sim_pressure_cbar() > 180 && w.sim_p_alert() === 1);
at(7, 1500);
assert.deepEqual([sim.inputs[0], w.sim_pressure_cbar(), w.sim_p_alert()], [0, 500, 0]);
at(8, 1020);
assert.deepEqual([w.sim_input_mv(), w.sim_vdda_mv(), w.sim_flags(), w.sim_p_alert()], [6004, 3100, 16, 3]);

// Shift the edge across a complete sampling period. Check the burst that
// may straddle the change and two more. Pressure remains at 1.84 bar.
function sweep(filter, lag, before, after) {
    let count = 0, minimum = 1000, maximum = 0;
    const model = circuit({ p: 1.84, v: before, events: [[0, { v: after }]] }, filter, lag);
    const initial = model.sample(-20);
    for (let us = 0; us < 20000; us += 10) {
        sim.reset();
        sim.feed(initial);
        assert.equal(w.sim_p_alert(), 0);
        for (const ms of [0, 20, 40]) {
            sim.feed(model.sample(ms - us / 1000));
            assert.equal(w.sim_flags(), 0);
            minimum = Math.min(minimum, w.sim_min_cbar());
            maximum = Math.max(maximum, w.sim_pressure_cbar());
        }
        // LOW stays active at 1.84 bar once entered.
        count += w.sim_p_alert() === 1;
    }
    return [count, minimum, maximum];
}

const rows = [];
for (const f of filters) {
    for (const lag of [0, 0.4, 0.8]) {
        const [rise, min] = sweep(f, lag, 4800, 5200);
        const [fall, , max] = sweep(f, lag, 5200, 4800);
        rows.push(`| ${f.c9} / ${f.c34} | ${lag.toFixed(1)} | ${rise} | ${(min / 100).toFixed(2)} | ${fall} | ${(max / 100).toFixed(2)} |`);
    }
}
const table = rows.join("\n");
console.log(table);
assert(fs.readFileSync("ELECTRICAL.md", "utf8").includes(table), "Review the step results in ELECTRICAL.md");
console.log("9 circuit scenarios, 1,809 scans and 36,000 excitation step cases passed");
