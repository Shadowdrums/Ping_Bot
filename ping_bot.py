#!/usr/bin/env python3
import socketserver, platform, subprocess, json, time, socket
from concurrent.futures import ThreadPoolExecutor, wait

MONITORED_SERVERS = [
    # Example:
    # "10.0.0.11",
    # "10.0.0.20",
    # "10.0.0.30"
]

REMOTE_PORT = <REMOTE_AGENT_PORT>
MAIN_PORT = <MAIN_SERVER_PORT>

REMOTE_TIMEOUT = 1.5
MAX_THREADS = 4

def get_local_uptime():
    try:
        with open("/proc/uptime") as f:
            return float(f.read().split()[0])
    except:
        return None

def get_local_users():
    try:
        out = subprocess.check_output(["who"], text=True)
        return [line.split()[0] for line in out.splitlines()]
    except:
        return []

def get_local_diag():
    return {
        "hostname": platform.node(),
        "os": platform.platform(),
        "uptime_seconds": get_local_uptime(),
        "users": get_local_users(),
        "timestamp": time.time()
    }

def poll_remote(ip):
    try:
        with socket.create_connection((ip, REMOTE_PORT), REMOTE_TIMEOUT) as s:
            s.settimeout(REMOTE_TIMEOUT)
            data = s.recv(4096).decode()
            return {"ip": ip, "status": "online", "data": json.loads(data)}
    except Exception as e:
        return {"ip": ip, "status": "offline", "error": str(e), "data": None}

def build_report():
    report = {"local": get_local_diag(), "remote": {}}

    with ThreadPoolExecutor(max_workers=MAX_THREADS) as pool:
        futures = {pool.submit(poll_remote, ip): ip for ip in MONITORED_SERVERS}
        done, not_done = wait(futures, timeout=REMOTE_TIMEOUT + 1)

        for fut in done:
            res = fut.result()
            report["remote"][res["ip"]] = res

        for fut in not_done:
            ip = futures[fut]
            report["remote"][ip] = {"ip": ip, "status": "offline", "error": "timeout"}

    return report

class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.sendall(b"Monitoring-Bot: send 'diag' or 'json'\n")
        try:
            cmd = self.request.recv(1024).decode().strip()
        except:
            return

        report = build_report()

        if cmd == "json":
            self.request.sendall(json.dumps(report, indent=2).encode() + b"\n")
            return

        lines = []
        loc = report["local"]
        lines.append("=== LOCAL SYSTEM ===")
        lines.append(f"Host: {loc['hostname']}")
        lines.append(f"OS: {loc['os']}")
        lines.append(f"Uptime: {loc['uptime_seconds']:.1f}s")
        lines.append(f"Users: {', '.join(loc['users']) or 'None'}")
        lines.append("\n=== REMOTE SYSTEMS ===")

        for ip, info in report["remote"].items():
            if info["status"] == "offline":
                lines.append(f"{ip}: OFFLINE ({info.get('error', 'no data')})")
            else:
                d = info["data"]
                lines.append(f"{ip}: ONLINE")
                lines.append(f"  Host: {d['hostname']}")
                lines.append(f"  Uptime: {d['uptime_seconds']:.1f}s")
                lines.append(f"  Users: {', '.join(d['users']) or 'None'}")

        self.request.sendall("\n".join(lines).encode() + b"\n")

if __name__ == "__main__":
    with socketserver.ThreadingTCPServer(("0.0.0.0", MAIN_PORT), Handler) as server:
        print(f"Ping Bot listening on port {MAIN_PORT}")
        server.serve_forever()
