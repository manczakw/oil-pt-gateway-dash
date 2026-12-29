"""Make an offline, interactive comparison of the two populations in a solver run."""
from base64 import b64encode
import csv
from io import BytesIO
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

from plot import COLORS, draw_board

PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>SCHEM-17 · Temperature by build</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0e1b29;color:#f7fbff;font:16px/1.45 system-ui,sans-serif}
main{width:min(1100px,94%);margin:2rem auto}h1{font-size:clamp(26px,4vw,36px);margin:.3rem 0 1.3rem}
header,b,output{color:#82e3cc}header{font-weight:bold;letter-spacing:.08em;font-size:13px}
.controls,.boards,.scale{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}
label,h2{font-weight:600}select,input{font:inherit;width:100%;margin:8px 0;accent-color:#82e3cc}
select{background:#1b3347;color:white;padding:9px;border:1px solid #547088;border-radius:6px}
output{float:right}input{height:42px}p,small,footer{color:#bdd0df}
h2{font-size:21px;margin:.65rem 0}small{float:right;font-weight:400;font-size:15px;margin-top:3px}
section{min-width:0}figure{position:relative;margin:0}img{display:block;width:100%;border-radius:5px}
i{background:#0e1b29;border:1px solid white;padding:1px 5px;color:white;font:600 13px system-ui;position:absolute;transform:translate(-50%,-50%);border-radius:5px}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px 0;border-bottom:1px solid #264459}
th{font-size:13px;color:#bdd0df}td:first-child,th:first-child{text-align:left}
.bad{color:#ffb08d;font-weight:bold}.warn{color:#f6d46f}.scale{align-items:center;margin-top:1.2em}
#bar{height:13px;border-radius:4px;background:linear-gradient(to right,GRADIENT)}
#ticks{display:flex;justify-content:space-between;font-size:13px}
footer{font-size:14px;margin-top:1.3rem}.note{border-left:3px solid #82e3cc;padding-left:13px}
@media(max-width:750px){.controls,.boards,.scale{grid-template-columns:1fr;gap:4px}body{font-size:14px}i{font-size:11px}}
</style>
<main><header>OIL PRESSURE GATEWAY &nbsp; / &nbsp; SCHEM-17</header><h1>Temperature by build</h1>
<div class="controls"><label>Simulation case<select id="pick">
<option value="hot">16 V · Reference cooling</option>
<option value="charging">14.4 V · Charging</option>
<option value="better_cooling">16 V · Better cooling</option>
<option value="weak">16 V · Weak cooling</option>
<option value="adverse">16 V · Weak cooling and higher losses</option>
<option value="high_line">18.5 V · High input stress</option>
<option value="limit_nominal">16 V · Sensor branch at 25.4 mA</option>
<option value="sensor_limit">16 V · Sensor branch at 34 mA</option>
<option value="heavy">16 V · Both branches heavily loaded</option>
<option value="overload">18.5 V · Both branches heavily loaded</option>
</select></label><label>Local ambient <output id="air"></output>
<input id="temp" type="range" min="20" max="90" value="80" step="1"></label></div>
<p class="note" id="inputs"></p>
<div class="boards"><section id="Full"></section><section id="AnalogOnly"></section></div>
<div class="scale"><div>Top surface · °C &nbsp; / &nbsp; Each marker locates a part.</div>
<div><div id="bar"></div><div id="ticks"></div></div></div>
<footer>Junction estimates above 125 °C appear in <span class="bad">peach</span>.
<span class="warn">Yellow</span> indicates less than 5 °C margin. The same copper is present in both builds. U13 uses the 125 °C automotive grade.
The slider offsets a constant-loss solution. Enclosure cooling, converter loss and package heat paths need measurement.
Overload results assume that protection never interrupts power. Treat them as warnings. Protection may cut in first.</footer>
</main><script>
const data=DATA, loc=LOC;
const el=id=>document.getElementById(id);
const names={U1:"5 V analog LDO",U2:"3.3 V LDO",U16:"Buck",U13:"2.5 V reference"};
function show(){
  const local=Number(el('temp').value), key=el('pick').value, pair=data[key], r=pair.Full;
  el('air').value=local+" °C";
  el('inputs').textContent=r.V_prot+" V after D2  ·  "+r.analog_mA+" mA analog  ·  "+r.digital_mA+
    " mA digital on Full  ·  "+r.h_W_m2K+" W/(m² K) per face  ·  "+Math.round(100*r.efficiency)+
    "% buck efficiency  ·  "+r.U2_ig_mA+" mA U2 ground current";
  el('ticks').innerHTML=Array.from({length:6},(_,i)=>"<span>"+(local+pair.span*i/5)+"</span>").join("");
  for (const id of ['Full','AnalogOnly']){
    const row=pair[id];
    let pins='', cells='';
    for (const part in names){
      if(!row[part+'_W'])continue;
      const t=row[part+'_Tj_C']+local-80, margin=125-t;
      const cls=margin<0?'bad':margin<5?'warn':'';
      const [x,y]=loc[part];
      pins+='<i style="left:'+x+'%;top:'+y+'%">'+part+'</i>';
      cells+='<tr><td>'+part+' · '+names[part]+'</td><td>'+Math.round(row[part+'_W']*1000)+
        ' mW</td><td class="'+cls+'">'+t.toFixed(1)+' °C</td></tr>';
    }
    el(id).innerHTML='<h2><small>'+row.board_W.toFixed(3)+' W on board</small>'+
      (id==='Full'?'Full':'Analog only')+'</h2><figure><img alt="Top surface temperature map" src="data:image/png;base64,'+
      row.map+'">'+pins+'</figure><table><tr><th>Part</th><th>Loss</th><th>Junction</th></tr>'+cells+'</table>';
  }
}
el("temp").oninput=show; el("pick").onchange=show; show();
</script></html>"""


def render(data, run, file):
    positions = {}
    for ref, (x, y) in data["positions"].items():
        if ref in ("U1", "U2", "U13", "U16"):
            positions[ref] = [(x-data["bounds"][0])/70*100, (y-data["bounds"][1])/52*100]
    with (run/"results.csv").open() as f:
        rows = list(csv.DictReader(f))
    both = {r["case"] for r in rows if r["build"] == "AnalogOnly"}
    pairs = {case: {} for case in sorted(both)}
    for r in rows:
        if r["case"] in both:
            pairs[r["case"]][r["build"]] = {k: float(v) for k, v in r.items()
                                            if k not in ("case", "build") and v}
    for case, pair in pairs.items():
        high = max(r["front_max_C"] for r in pair.values())
        span = int(max(55, np.ceil((high-80)/5)*5))
        for build, row in pair.items():
            field = np.load(run/f"{case}-{build}.npy")
            buf = BytesIO()
            # Preserve the physical colorbar endpoints, with a wider scale on overload.
            im = draw_board(80+(field-80)*55/span, data)
            im.quantize(192, dither=Image.Dither.NONE).save(buf, "PNG", optimize=True)
            row["map"] = b64encode(buf.getvalue()).decode()
        pair["span"] = span
    assert all(f'value="{key}"' in PAGE for key in pairs) and len(pairs) == 10
    page = PAGE.replace("GRADIENT", ",".join("#"+c for c in COLORS))
    file.write_text(page.replace("LOC", json.dumps(positions)).replace("DATA", json.dumps(pairs)))


if __name__ == "__main__":
    render(json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]), Path(sys.argv[3]))
