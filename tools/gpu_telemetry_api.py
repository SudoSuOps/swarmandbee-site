#!/usr/bin/env python3
"""Lightweight GPU telemetry API — serves live nvidia-smi data over HTTP.

Runs on swarmrails, exposes GPU metrics for the energy page.
Auto-refreshes every call (no caching — live data).

Usage:
    python3 gpu_telemetry_api.py --port 9094

Endpoint:
    GET /gpu → JSON with both GPUs' live metrics
"""
import json
import subprocess
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler


def get_gpu_data():
    """Read live GPU metrics from nvidia-smi."""
    try:
        result = subprocess.run([
            "nvidia-smi",
            "--query-gpu=index,name,temperature.gpu,power.draw,power.limit,utilization.gpu,utilization.memory,memory.used,memory.total,clocks.gr,clocks.mem,clocks.max.gr,clocks.max.mem",
            "--format=csv,noheader,nounits"
        ], capture_output=True, text=True, timeout=5)

        gpus = []
        for line in result.stdout.strip().split("\n"):
            parts = [p.strip() for p in line.split(",")]
            if len(parts) >= 13:
                gpus.append({
                    "index": int(parts[0]),
                    "name": parts[1],
                    "temp_c": float(parts[2]),
                    "power_w": float(parts[3]),
                    "power_limit_w": float(parts[4]),
                    "util_gpu_pct": float(parts[5]),
                    "util_mem_pct": float(parts[6]),
                    "mem_used_mb": float(parts[7]),
                    "mem_total_mb": float(parts[8]),
                    "clock_core_mhz": float(parts[9]),
                    "clock_mem_mhz": float(parts[10]),
                    "clock_core_max_mhz": float(parts[11]),
                    "clock_mem_max_mhz": float(parts[12]),
                    "power_pct": round(float(parts[3]) / float(parts[4]) * 100, 1),
                    "clock_pct": round(float(parts[9]) / float(parts[11]) * 100, 1),
                    "mem_pct": round(float(parts[7]) / float(parts[8]) * 100, 1),
                })
        return gpus
    except Exception as e:
        return [{"error": str(e)}]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/gpu" or self.path == "/gpu/":
            data = get_gpu_data()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps({"gpus": data}).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass  # Silence request logs


if __name__ == "__main__":
    port = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "--port" else 9094
    print(f"GPU telemetry API on :{port}")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
