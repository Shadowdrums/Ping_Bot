#!/usr/bin/env python3
import socketserver, platform, subprocess, json, time

PORT = <REMOTE_AGENT_PORT>

def get_uptime():
    try:
        with open("/proc/uptime") as f:
            return float(f.read().split()[0])
    except:
        return None

def get_users():
    try:
        out = subprocess.check_output(["who"], text=True)
        return [line.split()[0] for line in out.splitlines()]
    except:
        return []

def get_report():
    return {
        "hostname": platform.node(),
        "uptime_seconds": get_uptime(),
        "users": get_users(),
        "timestamp": time.time()
    }

class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        report = json.dumps(get_report())
        self.request.sendall(report.encode())

if __name__ == "__main__":
    with socketserver.ThreadingTCPServer(("0.0.0.0", PORT), Handler) as server:
        print(f"Remote agent listening on port {PORT}")
        server.serve_forever()
