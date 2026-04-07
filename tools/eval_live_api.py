#!/usr/bin/env python3
"""Live eval dashboard API — serves eval progress + GPU telemetry over HTTP.

The eval script writes progress to a JSON file. This API serves it
alongside live GPU data. The frontend polls every 2 seconds.

Usage:
    python3 eval_live_api.py --port 9095

Endpoints:
    GET /eval   → current eval progress + GPU state
    GET /       → live dashboard HTML
"""
import json
import subprocess
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

EVAL_PROGRESS = Path("/tmp/eval_live_progress.json")


def gpu_snapshot():
    try:
        result = subprocess.run([
            "nvidia-smi",
            "--query-gpu=index,power.draw,power.limit,temperature.gpu,utilization.gpu,memory.used,memory.total,clocks.gr,clocks.mem",
            "--format=csv,noheader,nounits"
        ], capture_output=True, text=True, timeout=5)
        gpus = []
        for line in result.stdout.strip().split("\n"):
            p = [x.strip() for x in line.split(",")]
            if len(p) >= 9:
                gpus.append({
                    "index": int(p[0]), "power_w": float(p[1]), "power_limit_w": float(p[2]),
                    "temp_c": float(p[3]), "util_pct": float(p[4]),
                    "mem_used_mb": float(p[5]), "mem_total_mb": float(p[6]),
                    "clock_mhz": float(p[7]), "mem_clock_mhz": float(p[8]),
                })
        return gpus
    except Exception:
        return []


def get_eval_state():
    try:
        if EVAL_PROGRESS.exists():
            return json.loads(EVAL_PROGRESS.read_text())
    except Exception:
        pass
    return {"phase": "waiting", "status": "No eval running"}


DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PROOF OF LOCATION — LIVE EVAL</title>
<style>
:root{--bg:#04040a;--card:#090912;--border:#141420;--text:#c8c8d0;--dim:#505068;--accent:#d4a017;--green:#22c55e;--red:#ef4444;--mono:'SF Mono','JetBrains Mono','Fira Code',monospace}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:var(--mono);background:var(--bg);color:var(--text);padding:20px}
h1{font-size:18px;color:var(--accent);letter-spacing:3px;margin-bottom:4px}
.sub{font-size:10px;color:var(--dim);margin-bottom:20px;letter-spacing:2px}
.live{width:8px;height:8px;border-radius:50%;background:var(--green);display:inline-block;margin-right:6px;animation:pulse 2s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:0.3}}

.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px}
.gpu-card{background:var(--card);border:1px solid var(--border);padding:16px}
.gpu-title{font-size:9px;letter-spacing:3px;color:var(--accent);margin-bottom:12px}
.gpu-big{font-size:36px;font-weight:800;margin-bottom:4px}
.gpu-row{display:flex;justify-content:space-between;padding:3px 0;font-size:11px;border-bottom:1px solid var(--border)}
.gpu-row:last-child{border:none}
.gpu-row .k{color:var(--dim)}.gpu-row .v{font-weight:600}
.bar-wrap{height:8px;background:var(--border);margin:8px 0}
.bar{height:100%;transition:width 0.5s}
.bar.power{background:var(--accent)}
.bar.mem{background:var(--green)}
.bar.util{background:#4a9eff}

.phase{background:var(--card);border:1px solid var(--border);padding:16px;margin-bottom:12px}
.phase-title{font-size:11px;letter-spacing:2px;color:var(--accent);font-weight:700;margin-bottom:8px}
.phase-status{font-size:13px;margin-bottom:6px}
.phase-detail{font-size:10px;color:var(--dim);line-height:1.8}

.results{background:var(--card);border:1px solid var(--border);padding:16px;margin-bottom:12px}
.results-title{font-size:9px;letter-spacing:3px;color:var(--accent);margin-bottom:10px}
.score-row{display:flex;justify-content:space-between;padding:4px 0;font-size:11px;border-bottom:1px solid var(--border)}
.score-row:last-child{border:none}
.score-row .winner-tuned{color:var(--green);font-weight:700}
.score-row .winner-base{color:var(--red)}
.score-row .winner-tie{color:var(--dim)}

.log{background:var(--card);border:1px solid var(--border);padding:12px;font-size:10px;color:var(--dim);line-height:1.8;max-height:200px;overflow-y:auto}
.log-line{white-space:pre-wrap}

.footer{font-size:8px;color:var(--dim);text-align:center;margin-top:16px;letter-spacing:2px}
</style>
</head>
<body>
<h1><span class="live"></span>PROOF OF LOCATION — LIVE EVAL</h1>
<div class="sub">CLEAN ROOM PROTOCOL · COLD START · ZERO CONTAMINATION</div>

<div class="grid">
  <div class="gpu-card">
    <div class="gpu-title">GPU 0 — RTX PRO 6000 BLACKWELL</div>
    <div class="gpu-big" id="g0-power">--W</div>
    <div class="bar-wrap"><div class="bar power" id="g0-power-bar" style="width:0%"></div></div>
    <div class="gpu-row"><span class="k">temp</span><span class="v" id="g0-temp">--°C</span></div>
    <div class="gpu-row"><span class="k">util</span><span class="v" id="g0-util">--%</span></div>
    <div class="gpu-row"><span class="k">vram</span><span class="v" id="g0-mem">-- / -- GB</span></div>
    <div class="gpu-row"><span class="k">core</span><span class="v" id="g0-clock">-- MHz</span></div>
    <div class="gpu-row"><span class="k">mem</span><span class="v" id="g0-memclk">-- MHz</span></div>
  </div>
  <div class="gpu-card">
    <div class="gpu-title">GPU 1 — RTX PRO 6000 BLACKWELL</div>
    <div class="gpu-big" id="g1-power">--W</div>
    <div class="bar-wrap"><div class="bar power" id="g1-power-bar" style="width:0%"></div></div>
    <div class="gpu-row"><span class="k">temp</span><span class="v" id="g1-temp">--°C</span></div>
    <div class="gpu-row"><span class="k">util</span><span class="v" id="g1-util">--%</span></div>
    <div class="gpu-row"><span class="k">vram</span><span class="v" id="g1-mem">-- / -- GB</span></div>
    <div class="gpu-row"><span class="k">core</span><span class="v" id="g1-clock">-- MHz</span></div>
    <div class="gpu-row"><span class="k">mem</span><span class="v" id="g1-memclk">-- MHz</span></div>
  </div>
</div>

<div class="phase">
  <div class="phase-title" id="phase-name">WAITING</div>
  <div class="phase-status" id="phase-status">No eval running</div>
  <div class="phase-detail" id="phase-detail"></div>
  <div class="bar-wrap"><div class="bar util" id="progress-bar" style="width:0%"></div></div>
</div>

<div class="results" id="results-box" style="display:none">
  <div class="results-title">SCORING RESULTS</div>
  <div id="results-rows"></div>
</div>

<div class="results" id="dims-box" style="display:none">
  <div class="results-title">FIVE COORDINATES (running avg)</div>
  <div id="dims-rows"></div>
</div>

<div class="log" id="log"></div>

<div class="footer">SWARM & BEE · swarmandbee.ai/eval · VALIDATE THE VALIDATOR</div>

<script>
const $=id=>document.getElementById(id);

function updateGPU(idx, g) {
    const p = idx === 0 ? 'g0' : 'g1';
    $(p+'-power').textContent = g.power_w.toFixed(0) + 'W';
    $(p+'-power-bar').style.width = (g.power_w / g.power_limit_w * 100) + '%';
    $(p+'-power-bar').style.background = g.power_w > 400 ? '#ef4444' : g.power_w > 200 ? '#d4a017' : '#22c55e';
    $(p+'-temp').textContent = g.temp_c + '°C';
    $(p+'-util').textContent = g.util_pct + '%';
    $(p+'-mem').textContent = (g.mem_used_mb/1024).toFixed(1) + ' / ' + (g.mem_total_mb/1024).toFixed(0) + ' GB';
    $(p+'-clock').textContent = g.clock_mhz.toFixed(0) + ' MHz';
    $(p+'-memclk').textContent = g.mem_clock_mhz.toFixed(0) + ' MHz';
}

function updatePhase(ev) {
    $('phase-name').textContent = (ev.phase || 'waiting').toUpperCase();
    $('phase-status').textContent = ev.status || '';
    $('phase-detail').textContent = ev.detail || '';
    if (ev.progress != null && ev.total) {
        $('progress-bar').style.width = (ev.progress / ev.total * 100) + '%';
    }

    // Results
    if (ev.results && ev.results.length > 0) {
        $('results-box').style.display = 'block';
        let html = '';
        for (const r of ev.results.slice(-15)) {
            const cls = r.winner === 'TUNED' ? 'winner-tuned' : r.winner === 'BASE' ? 'winner-base' : 'winner-tie';
            html += '<div class="score-row"><span>' + (r.query || '').slice(0,50) + '...</span>';
            html += '<span>base=' + r.base_score.toFixed(3) + '</span>';
            html += '<span>tuned=' + r.tuned_score.toFixed(3) + '</span>';
            html += '<span class="' + cls + '">' + r.winner + '</span></div>';
        }
        $('results-rows').innerHTML = html;
    }

    // Dimensions
    if (ev.dim_base && ev.dim_tuned) {
        $('dims-box').style.display = 'block';
        const dims = ['accuracy','completeness','specificity','structure','domain_expertise'];
        let html = '';
        for (const d of dims) {
            const b = ev.dim_base[d] != null ? ev.dim_base[d].toFixed(3) : '--';
            const t = ev.dim_tuned[d] != null ? ev.dim_tuned[d].toFixed(3) : '--';
            const delta = (ev.dim_tuned[d] != null && ev.dim_base[d] != null) ?
                (ev.dim_tuned[d] - ev.dim_base[d]).toFixed(3) : '--';
            html += '<div class="score-row"><span style="min-width:140px">' + d + '</span>';
            html += '<span>base=' + b + '</span><span>tuned=' + t + '</span>';
            html += '<span style="color:' + (parseFloat(delta) > 0.01 ? '#22c55e' : parseFloat(delta) < -0.01 ? '#ef4444' : '#505068') + '">' + (parseFloat(delta) >= 0 ? '+' : '') + delta + '</span></div>';
        }
        $('dims-rows').innerHTML = html;
    }

    // Log
    if (ev.log) {
        $('log').innerHTML = ev.log.slice(-20).map(l => '<div class="log-line">' + l + '</div>').join('');
        $('log').scrollTop = $('log').scrollHeight;
    }
}

async function refresh() {
    try {
        // Try relative path first (direct), then absolute (via nginx proxy)
        const base = window.location.port === '9095' ? '/eval' : '/eval/api/';
        const r = await fetch(base);
        const d = await r.json();
        if (d.gpus) for (const g of d.gpus) updateGPU(g.index, g);
        if (d.eval) updatePhase(d.eval);
    } catch(e) {}
}

refresh();
setInterval(refresh, 2000);
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(DASHBOARD_HTML.encode())
        elif self.path == "/eval" or self.path == "/eval/":
            data = {
                "gpus": gpu_snapshot(),
                "eval": get_eval_state(),
            }
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "--port" else 9095
    print(f"Eval live dashboard on http://localhost:{port}")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
