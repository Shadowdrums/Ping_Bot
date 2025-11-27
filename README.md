# Distributed Remote Diagnostics System

This project provides a secure, lightweight, and private system for
monitoring multiple internal servers from a single central monitoring
server.\
Communication uses simple TCP sockets, with monitored servers exposing a
diagnostics agent on an internal port (not externally accessible).\
The main server connects to each monitored server, collects system data,
and provides both a JSON and human-readable diagnostic summary.

All identifying networking details (IP addresses, ports, hostnames) have
been scrubbed in this shared version.

------------------------------------------------------------------------

## 📁 Project Structure

    project/
    │
    ├── main_server/
    │   ├── monitor_bot.py
    │   └── monitor-bot.service
    │
    └── monitored_server/
        ├── diagnostics_agent.py
        └── diagnostics-agent.service

------------------------------------------------------------------------

## 🚀 How It Works

### **On each monitored server**

A Python diagnostics agent listens on an **internal-only TCP port** and
responds with: - Hostname - Uptime - Logged‑in users - Timestamp

### **On the main monitoring server**

A monitor script: - Connects to each server's agent - Collects
diagnostics - Displays results as: - Human‑readable output - JSON

The main server is the only machine exposed to external access if
desired.\
All monitored servers remain internal and isolated.

------------------------------------------------------------------------

## 🔧 Installation (Monitored Servers)

### 1. Copy `diagnostics_agent.py` to your server

### 2. Install the systemd service

Create the unit file:

    sudo nano /etc/systemd/system/diagnostics-agent.service

Paste:

    [Unit]
    Description=Diagnostics Agent Service
    After=network.target

    [Service]
    ExecStart=/usr/bin/python3 /path/to/diagnostics_agent.py
    WorkingDirectory=/path/to/
    Restart=always
    User=monitoruser

    [Install]
    WantedBy=multi-user.target

Then enable:

    sudo systemctl daemon-reload
    sudo systemctl enable diagnostics-agent
    sudo systemctl start diagnostics-agent

------------------------------------------------------------------------

## 🖥️ Installation (Main Server)

### 1. Copy `monitor_bot.py` to your main server

### 2. Install the systemd service

    sudo nano /etc/systemd/system/monitor-bot.service

Paste:

    [Unit]
    Description=Monitor Bot (Central Server)
    After=network.target

    [Service]
    ExecStart=/usr/bin/python3 /path/to/monitor_bot.py
    WorkingDirectory=/path/to/
    Restart=always
    User=monitoradmin

    [Install]
    WantedBy=multi-user.target

Enable it:

    sudo systemctl daemon-reload
    sudo systemctl enable monitor-bot
    sudo systemctl start monitor-bot

------------------------------------------------------------------------

## 🧪 Testing

### Test monitored server manually

    echo "test" | nc 127.0.0.1 <internal_port>

### Test the main server

    echo "diag" | nc 127.0.0.1 <main_server_port>

------------------------------------------------------------------------

## 🛡️ Security Notes

-   Monitored servers use **internal‑only** ports.
-   No external exposure unless manually configured.
-   Simple design makes it easy to integrate with fail2ban, firewall
    rules, or VPN tunnels.

------------------------------------------------------------------------

## 👍 Summary

This project gives you: - A simple private monitoring system\
- No cloud services\
- No internet exposure\
- Fully self‑hosted, internal‑only monitoring

Perfect for homelabs, onion‑services, air‑gapped networks, and internal
clusters.
