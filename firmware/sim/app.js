"use strict";

const $ = id => document.getElementById(id);
let sim;
try {
    sim = simulator("{{wasm}}");
} catch (error) {
    $("error").hidden = false;
    throw error;
}

const { wasm, scan, pixels, edgePixels } = sim;
const canvas = $("oled");
const context = canvas.getContext("2d", { alpha: false });
const alternate = $("invertedOled").getContext("2d", { alpha: false });
const bitmap = context.createImageData(128, 64);
const labels = ["", "LOW", "HOT", "ERR"];
const sliders = [$("pressure"), $("temperature"), $("supply")];
const switches = Array.from(document.querySelectorAll("fieldset input"));
let current, end, intervals, manual = false, running = false;
let lastTick, remainder = 0;

function sizePanel() {
    // Limit zoom to whole multiples of the native grid wherever space permits.
    const width = $("viewer").clientWidth;
    const sideBySide = $("viewer").classList.contains("split") && width >= 660;
    const available = sideBySide ? (width - 164) / 2 : width - (innerWidth <= 670 ? 58 : 108);
    let maxHeight = document.body.classList.contains("focused")
        ? Math.max(128, innerHeight - 330) : innerHeight < 780 ? 256 : 320;
    if ($("viewer").classList.contains("split") && !sideBySide) maxHeight = 128;
    if (maxHeight > 320) maxHeight -= 32;
    const zoom = Math.max(1, Math.floor(Math.min(available / 128, maxHeight / 64)));
    const native = $("viewer").classList.contains("native");
    canvas.style.width = alternate.canvas.style.width = 128 * (native ? 1 : zoom) + "px";
}

function inspect(pressure, temp) {
    const p = wasm.sim_pressure_cbar(), t = wasm.sim_temperature_decic();
    const volts = mv => mv ? (mv / 1000).toFixed(3) + " V" : "—";
    $("pair").textContent = wasm.sim_adc_pressure() + " / " + wasm.sim_adc_excitation();
    $("excitation").textContent = volts(wasm.sim_sensor_mv());
    $("normalized").textContent = volts(wasm.sim_normalized_mv());
    $("measuredP").textContent = p < 0 ? "—" : (p / 100).toFixed(2) + " bar";
    $("shownP").textContent = pressure;
    $("ntcCode").textContent = wasm.sim_adc_ntc();
    const r = wasm.sim_ntc_deciohm();
    $("ntcOhm").textContent = r ? (r / 10).toFixed(1) + " Ω" : "—";
    $("measuredT").textContent = t < -400 ? "—" : (t / 10).toFixed(1) + " °C";
    $("shownT").textContent = temp;
    $("pressureAlert").textContent = labels[wasm.sim_p_alert()];
    $("temperatureAlert").textContent = labels[wasm.sim_t_alert()];
    $("rails").textContent = volts(wasm.sim_input_mv()) + " / " + volts(wasm.sim_vdda_mv());
    $("age").textContent = wasm.sim_frame_age_ms() + " ms";

    // Interpret the firmware's fault bits (measure.h). Never derive alerts
    // from the rounded digits or from the requested simulation inputs.
    const flags = wasm.sim_flags(), reasons = [];
    if (flags & 4) reasons.push("PA1 reports a sensor supply fault.");
    if (flags & 16) reasons.push("Excitation is outside the pressure sensor range.");
    if (flags & 32) reasons.push("Pressure signal out of range.");
    if (flags & 64) reasons.push("NTC input out of range.");
    if (wasm.sim_temperature_step()) reasons.push("Sudden temperature change detected.");
    if (!reasons.length && (wasm.sim_p_alert() === 3 || wasm.sim_t_alert() === 3))
        reasons.push("Waiting for stable readings after a fault.");
    $("reason").textContent = reasons.join(" ") ||
        "The firmware checks pressure and temperature before rounding the OLED digits. Warnings can remain during recovery.";
}

function coverage(bytes) {
    let count = 0;
    for (const byte of bytes) {
        for (let bits = byte; bits; bits &= bits - 1) ++count;
    }
    return (100 * count / 8192).toFixed(1) + "% lit";
}

function paint() {
    if (!$("baseView").hidden) {
        $("edgeLit").textContent = coverage(edgePixels);
        renderPixels(edgePixels, bitmap.data);
        context.putImageData(bitmap, 0, 0);
    }
    if (!$("flashView").hidden) {
        $("flashLit").textContent = coverage(pixels);
        renderPixels(pixels, bitmap.data);
        alternate.putImageData(bitmap, 0, 0);
    }
    const [p, t, v, faults] = sim.inputs;
    $("pRead").textContent = faults & 1 ? "Open" : (p / 100).toFixed(2) + " bar";
    $("tRead").textContent = faults & 2 ? "Open" : (t / 10).toFixed(1) + " °C";
    $("vRead").textContent = faults & 4 ? "PA1 fault" : (v / 1000).toFixed(3) + " V";
    const warnings = [labels[wasm.sim_p_alert()], labels[wasm.sim_t_alert()]].filter(Boolean);
    const status = [...new Set(warnings)].join(" + ") + (wasm.sim_inverted() ? " · Pulse" : "");
    if ($("badge").textContent !== status) $("badge").textContent = status;

    const pressure = wasm.sim_pressure() < 0 ? "unavailable" : (wasm.sim_pressure() / 10).toFixed(1) + " bar";
    const temp = wasm.sim_temperature() < -40 ? "unavailable" : wasm.sim_temperature() + " °C";
    const description = "Oil pressure " + pressure + ", temperature " + temp + ". " + status;
    canvas.setAttribute("aria-label", description);
    alternate.canvas.setAttribute("aria-label", "Full flash. " + description);
    if (!$("readings").hidden) inspect(pressure, temp);
    if (!$("lab").hidden) drawChart();
    $("elapsed").textContent = seconds(sim.time);
    if (!manual) {
        $("seek").value = sim.time;
        $("seek").setAttribute("aria-valuetext", seconds(sim.time) + " seconds");
        progress($("seek"));
    }
}

function progress(input) {
    input.style.setProperty("--progress", 100 * (input.value - input.min) / (input.max - input.min) + "%");
}

function seconds(ms) { return (ms / 1000).toFixed(2); }

function player(on) {
    running = on;
    lastTick = performance.now();
    remainder = 0;
    const verb = running ? "Pause" : !manual && sim.time === end ? "Replay" : "Play";
    $("state").textContent = running ? "Running" : "Paused";
    $("state").classList.toggle("running", running);
    $("toggle").title = verb + " (Space)";
    $("toggle").setAttribute("aria-label", verb);
    $("toggle").querySelector("use").setAttribute("href", running ? "#pause" : "#play");
}

function advance() {
    if (manual) sim.step(manualInputs());
    else if (sim.time < end) sim.seek(current.points, sim.time + scan);
    else if ($("repeat").ariaPressed === "true") sim.seek(current.points, 0);
    if (!manual && sim.time === end && $("repeat").ariaPressed !== "true") player(false);
}

function tick(timestamp) {
    if (running) {
        remainder += Math.max(0, Math.min(timestamp - lastTick, 100)) * Number($("speed").value);
        lastTick = timestamp;
        if (remainder >= scan) {
            while (running && remainder >= scan) {
                remainder -= scan;
                advance();
            }
            paint();
        }
    }
    requestAnimationFrame(tick);
}

function position(ms) {
    sim.seek(current.points, ms);
    player(false);
    paint();
}

function restart(play) {
    sim.reset();
    advance();
    paint();
    player(play);
}

function manualInputs() {
    const flags = switches.reduce((mask, box) => mask | (box.checked ? Number(box.value) : 0), 0);
    return [...sliders.map(slider => Number(slider.value)), flags];
}

function updateControls() {
    const [p, t, v] = manualInputs();
    const values = [(p / 100).toFixed(2) + " bar", (t / 10).toFixed(1) + " °C", (v / 1000).toFixed(3) + " V"];
    sliders.forEach((slider, i) => {
        slider.setAttribute("aria-valuetext", values[i]);
        $(["pSet", "tSet", "vSet"][i]).value = values[i];
        progress(slider);
    });
}

function sidebar(tab) {
    for (const [name, panel] of [["presets", "scenes"], ["circuit", "lab"], ["controls", "manual"], ["inspect", "readings"]]) {
        $(name).ariaPressed = String(name === tab);
        $(panel).hidden = name !== tab;
    }
}

function mode(useManual, play) {
    manual = useManual;
    sidebar(manual ? "controls" : current.points.sample ? "circuit" : "presets");
    $("track").hidden = $("repeat").hidden = manual;
    $("title").textContent = manual ? "Manual inputs" : current.name;
    $("duration").textContent = manual ? "" : " / " + seconds(end);
    $("jump").hidden = manual || intervals.length === 0;
    restart(play);
}

function scenario(item, play) {
    current = item;
    end = item.points.duration ?? item.points.at(-1)[0];
    intervals = sim.intervals(item.points);
    if (item.points.sample) buildTrace(item.points);
    Array.from($("scenes").children).forEach((button, i) => {
        button.ariaPressed = String(scenarios[i] === item);
    });
    $("seek").max = end;
    $("seek").step = scan;
    $("ranges").replaceChildren();
    for (const [from, to] of intervals) {
        const span = document.createElement("span");
        span.style.left = from * 100 / end + "%";
        span.style.width = (to - from) * 100 / end + "%";
        $("ranges").append(span);
    }
    mode(false, play);
}

for (const item of scenarios) {
    const button = document.createElement("button");
    const duration = item.points[item.points.length - 1][0] / 1000;
    button.innerHTML = '<svg aria-hidden="true"><use href="#' + item.icon + '"/></svg>' +
        '<span>' + item.name + '<small>' + item.hint + '</small></span><span class="duration">' + duration + 's</span>';
    button.onclick = () => scenario(selectedScene = item, true);
    $("scenes").append(button);
}
$("controls").onclick = () => manual ? sidebar("controls") : mode(true, true);
let selectedScene = scenarios[0];
$("presets").onclick = () => {
    if (manual || current.points.sample) scenario(selectedScene, false);
    else sidebar("presets");
};
$("inspect").onclick = () => { sidebar("inspect"); paint(); };
const layouts = ["edges", "flash", "compare"];
for (const layout of layouts) {
    $(layout).onclick = () => {
        for (const id of layouts) $(id).ariaPressed = String(id === layout);
        $("baseView").hidden = layout === "flash";
        $("flashView").hidden = layout === "edges";
        $("viewer").classList.toggle("split", layout === "compare");
        sizePanel();
        paint();
    };
}
$("manual").oninput = updateControls;
$("defaults").onclick = () => {
    for (const slider of sliders) slider.value = slider.defaultValue;
    for (const box of switches) box.checked = false;
    updateControls();
    restart(true);
};

$("seek").oninput = () => position(Number($("seek").value));
$("step").onclick = () => { player(false); advance(); paint(); };
$("reset").onclick = () => restart(true);
$("toggle").onclick = () => {
    if (!manual && sim.time === end) restart(true);
    else player(!running);
};
$("repeat").onclick = () => { $("repeat").ariaPressed = String($("repeat").ariaPressed !== "true"); };
$("jump").onclick = () => position((intervals.find(([from]) => from > sim.time) || intervals[0])[0]);
$("native").onclick = () => {
    $("native").ariaPressed = String($("viewer").classList.toggle("native"));
    sizePanel();
};
$("focus").onclick = () => {
    const expanded = document.body.classList.toggle("focused");
    $("focus").title = expanded ? "Exit expanded view (Esc)" : "Expand display";
    $("focus").setAttribute("aria-label", $("focus").title);
    $("focus").querySelector("use").setAttribute("href", expanded ? "#shrink" : "#expand");
    sizePanel();
};
$("help").onclick = () => { player(false); $("guideBox").showModal(); };
document.addEventListener("visibilitychange", () => { if (document.hidden) player(false); });
document.addEventListener("keydown", event => {
    if ($("guideBox").open || event.ctrlKey || event.altKey || event.metaKey) return;
    if (event.key === "Escape" && document.body.classList.contains("focused")) $("focus").click();
    if (event.target.matches("input, select")) return;
    if (event.key === "ArrowRight") $("step").click();
    else if (event.key === "ArrowLeft" && !manual) position(Math.max(0, sim.time - scan));
    else if (event.code === "KeyR") restart(true);
    else if (event.code === "Space" && !event.target.matches("button:focus-visible")) $("toggle").click();
    else return;
    event.preventDefault();
});
// Build only the selected synthetic trace. The dashboard never stores a log.
let trace = [], series, digits;
function buildTrace(model) {
    trace = [];
    sim.reset();
    for (let t = 0; t <= model.duration; t += scan) {
        sim.seek(model, t);
        const [p, temp] = sim.inputs;
        const pressure = n => n < 0 ? null : n / 100;
        const degree = n => n < -400 ? null : n / 10;
        const v = wasm.sim_vdda_mv() / (4095 * 1000);
        const held = wasm.sim_temperature();
        trace.push({
            pressure: [p / 100, pressure(wasm.sim_pressure_cbar()), pressure(wasm.sim_min_cbar()),
                       pressure(wasm.sim_pressure() * 10)],
            temperature: [temp / 10, degree(wasm.sim_temperature_decic()), degree(wasm.sim_max_decic()),
                          held < -40 ? null : held],
            volts: [wasm.sim_adc_pressure() * v, wasm.sim_adc_excitation() * v,
                    wasm.sim_adc_ntc() * v, wasm.sim_vdda_mv() / 1000]
        });
    }
    sim.reset();
    legend();
}

const colors = ["#78d8ba", "#92baff", "#ffaa62", "#e7d6ff"];
function legend() {
    const mode = $("trace").value;
    $("zoomNote").hidden = mode !== "zoom";
    $("chart").style.cursor = mode === "zoom" ? "default" : "crosshair";
    series = mode === "zoom" ? ["True", "Paired", "LOW", "Sync"] :
        mode === "volts" ? ["IN0", "IN6", "IN2", "VDDA"] :
        ["True", "Mean", mode === "pressure" ? "Min" : "Max", "OLED"];
    digits = mode === "volts" || mode === "zoom" ? 3 : mode === "pressure" ? 2 : 1;
    $("legend").replaceChildren();
    series.forEach((name, i) => {
        const row = document.createElement("div");
        row.style.color = colors[i];
        row.textContent = name;
        row.append(document.createElement("b"));
        $("legend").append(row);
    });
}

const left = 43, right = 10;
function drawChart() {
    const chart = $("chart"), width = chart.clientWidth, height = chart.clientHeight;
    if (!width || !height) return;
    const mode = $("trace").value, zoom = mode === "zoom";
    const values = zoom ? current.points.pressureWindow(sim.time, wasm.sim_low_cbar() / 100)
                        : trace.map(row => row[mode]);
    const data = values.flat().filter(x => x !== null);
    const low = Math.min(...data), high = Math.max(...data);
    const pad = Math.max(mode === "temperature" ? 0.5 : 0.02, (high - low) * 0.12);
    const ticks = high - low < pad ? [(high + low) / 2] : [low, high];
    const x = i => left + (width - left - right) * i / (values.length - 1);
    const y = v => 12 + (height - 38) * (high + pad - v) / (high - low + 2 * pad);
    chart.width = width * devicePixelRatio;
    chart.height = height * devicePixelRatio;
    const ctx = chart.getContext("2d");
    ctx.scale(devicePixelRatio, devicePixelRatio);
    ctx.font = "11px monospace";
    ctx.strokeStyle = "#333840";
    ctx.fillStyle = "#afb5be";
    for (const v of ticks) {
        ctx.fillText(v.toFixed(Math.min(digits, 2)), 0, y(v) + 4);
        ctx.beginPath();
        ctx.moveTo(left, y(v));
        ctx.lineTo(width - right, y(v));
        ctx.stroke();
    }
    ctx.textAlign = "center";
    if (zoom) {
        for (let i = 0; i <= 200; i += 40) ctx.fillText((i - 40) / 20 + "ms", x(i), height - 3);
    } else {
        for (let t = 0; t <= end; t += 1000) ctx.fillText(t / 1000 + "s", x(t / scan), height - 3);
    }
    const now = zoom ? 40 : sim.time / scan;
    // Dashed and thin overlays leave coincident traces visible.
    for (const i of [1, 3, 0, 2]) {
        ctx.beginPath();
        ctx.lineWidth = i === 1 ? 2.8 : 1.5;
        ctx.strokeStyle = colors[i];
        ctx.setLineDash([[7, 5], [], [2, 4], []][i]);
        let connected = false;
        values.forEach((row, j) => {
            if (row[i] === null) {
                connected = false;
                return;
            }
            if (connected) {
                if (!zoom) ctx.lineTo(x(j), y(values[j - 1][i]));
                ctx.lineTo(x(j), y(row[i]));
            } else {
                ctx.moveTo(x(j), y(row[i]));
            }
            connected = true;
        });
        ctx.stroke();
    }
    ctx.setLineDash([]);
    ctx.strokeStyle = "#ffffff90";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(x(now), 4);
    ctx.lineTo(x(now), height - 18);
    ctx.stroke();
    const readings = [];
    values[now].forEach((value, i) => {
        const formatted = value === null ? "—" : value.toFixed(digits);
        $("legend").children[i].lastChild.textContent = formatted;
        readings.push(series[i] + " " + formatted);
        if (value !== null) {
            ctx.fillStyle = colors[i];
            ctx.beginPath();
            ctx.arc(x(now), y(value), 3, 0, Math.PI * 2);
            ctx.fill();
        }
    });
    chart.setAttribute("aria-label", $("trace").selectedOptions[0].text + ". " + readings.join(", "));
}
$("chart").onclick = e => {
    if ($("trace").value === "zoom") return;
    const fraction = (e.offsetX - left) / ($("chart").clientWidth - left - right);
    position(scan * Math.round(Math.max(0, Math.min(1, fraction)) * end / scan));
};

for (const item of experiments) $("experiment").add(new Option(item.name));
for (const item of filters) $("filter").add(new Option(item.name));
function experiment(preserve) {
    const time = sim.time;
    const index = $("experiment").selectedIndex;
    const test = experiments[index];
    const adjustable = Boolean(test.adjustable);
    $("zoom").hidden = !adjustable;
    $("filterControls").hidden = !adjustable;
    const model = adjustable ? circuit(test, filters[$("filter").selectedIndex], Number($("delay").value))
                             : circuit(test);
    $("note").textContent = test.note;
    if (!preserve) $("trace").value = model.temperature ? "temperature" : "pressure";
    scenario({ name: test.name, points: model }, false);
    if (preserve) position(time);
    else $("event").click();
}
$("event").onclick = () => {
    const first = intervals.find(([from]) => from > 0);
    position(first && first[0] <= 1100 ? first[0] : 1000);
};
$("experiment").onchange = () => experiment(false);
$("filter").onchange = $("delay").onchange = () => experiment(true);
$("trace").onchange = () => { legend(); drawChart(); };
$("circuit").onclick = () => {
    if (manual || !current.points.sample) experiment(false);
    else { sidebar("circuit"); paint(); }
};

window.addEventListener("resize", () => {
    sizePanel();
    if (!$("lab").hidden) drawChart();
});
sizePanel();
updateControls();
scenario(scenarios[0], false);
requestAnimationFrame(tick);
