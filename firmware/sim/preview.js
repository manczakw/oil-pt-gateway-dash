"use strict";

// Render the offline player's RGBA output directly, one scan per frame.
const fs = require("node:fs");
const { execFileSync } = require("node:child_process");
const { scenarios, simulator, renderPixels } = require("./replay.js");
const sim = simulator(fs.readFileSync("build/simulator.wasm", "base64"));

function preview({ name, points }, compare = false) {
    sim.reset();
    const length = points.at(-1)[0] / sim.scan;
    const width = compare ? 268 : 128;
    const stride = width * 64 * 4;
    const input = Buffer.alloc(length * stride);
    for (let i = 0; i < length; ++i) {
        sim.seek(points, i * sim.scan);
        const frame = input.subarray(i * stride, (i + 1) * stride);
        if (!compare) {
            renderPixels(sim.pixels, frame);
            continue;
        }
        frame.fill(Buffer.from([40, 43, 48, 255]));
        for (const [offset, pixels] of [[0, sim.edgePixels], [140, sim.pixels]]) {
            const panel = Buffer.alloc(128 * 64 * 4);
            renderPixels(pixels, panel);
            for (let y = 0; y < 64; ++y)
                panel.copy(frame, (y * width + offset) * 4, y * 512, (y + 1) * 512);
        }
    }
    const filename = "build/" + (compare ? "compare" : name.toLowerCase().replaceAll(" ", "-")) + ".gif";
    execFileSync("magick", ["-size", width + "x64", "-depth", "8", "-delay", String(sim.scan / 10),
        "rgba:-", "-layers", "RemoveDups", "-sample", compare ? "300%" : "400%", "-loop", "0",
        "-layers", "Optimize", filename], { input });
    console.log(filename);
}

for (const scenario of scenarios) preview(scenario);
preview(scenarios.find(s => s.name === "Combined warnings"), true);
