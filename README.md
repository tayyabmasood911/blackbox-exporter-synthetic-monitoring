# Blackbox Exporter Synthetic Monitoring Architecture

<div align="center">

[![Status](https://img.shields.io/badge/status-production--ready-brightgreen?style=for-the-badge&logo=prometheus)]()
[![Domain](https://img.shields.io/badge/domain-Observability%20%26%20Synthetics-blueviolet?style=for-the-badge)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)
[![Security Policy](https://img.shields.io/badge/security-hardened-red?style=for-the-badge&logo=shield)](SECURITY.md)

</div>

---

## 📌 Executive Summary

**Blackbox Exporter Synthetic Monitoring** provides an outside-in observability setup for measuring endpoint availability, network latency, and TLS certificate validity across HTTP, TCP, DNS, and ICMP targets.

Operating in tandem with Prometheus, this system performs active synthetic probing over Layer 3 (ICMP), Layer 4 (TCP connect & banner matching), and Layer 7 (HTTP/HTTPS GET/POST and DNS resolution), translating raw network probe responses into high-resolution Service Level Indicators (SLIs) to safeguard SLA/SLO budgets.

### Key Operational Outcomes
- **Comprehensive Protocol Coverage:** Probes endpoints across HTTP 2xx, HTTP POST payloads, TCP sockets, DNS nameservers, and ICMP ping.
- **Proactive SSL/TLS Monitoring:** Automatically tracks TLS handshake duration and alerts ahead of certificate expiration via `probe_ssl_earliest_cert_expiry`.
- **Zero-Touch Target Relabeling:** Uses standard Prometheus `relabel_configs` to decouple target URL lists from the Blackbox exporter container address.
- **Microsecond Resolution:** Captures granular latency breakdowns including DNS lookup, TCP connect, TLS handshake, and Time-To-First-Byte (TTFB).

---

## 🏗️ System Architecture

The following pure-white vector diagram outlines the probing lifecycle from Prometheus scrape jobs through Blackbox protocol modules to monitored infrastructure assets:

<div align="center">
  <img src="docs/architecture.svg" alt="Blackbox Exporter Synthetic Monitoring Architecture" width="100%" />
</div>

---

## ✨ Prober Modules & Capabilities

| Module | Protocol Layer | Detection Capabilities | Key Output Metric |
| :--- | :--- | :--- | :--- |
| `http_2xx` | Layer 7 (HTTP/S) | Status code validation (200, 201, 204), TLS cert expiry, TTFB | `probe_http_status_code`, `probe_duration_seconds` |
| `http_post_2xx`| Layer 7 (HTTP POST) | Synthetic JSON payload health check, authentication headers | `probe_http_content_length`, `probe_success` |
| `tcp_connect` | Layer 4 (TCP) | Socket handshake latency, banner matching, DB/cache availability | `probe_tcp_connect_time_seconds`, `probe_success` |
| `dns` | Layer 7 (DNS) | UDP/TCP transport, SOA/A record lookup, NOERROR validation | `probe_dns_lookup_time_seconds`, `probe_success` |
| `icmp` | Layer 3 (ICMP) | Raw socket ping, round-trip time (RTT), network packet loss | `probe_ip_protocol`, `probe_duration_seconds` |

---

## 📂 Repository Layout

```text
.
├── config.yml                   # Enterprise Blackbox Exporter configuration with all 4 prober modules
├── blackbox.yml                 # Lightweight modular prober definitions
├── prometheus.yml               # Prometheus scrape configuration with target relabeling
├── alert.rules.yml              # Prometheus alert rules (EndpointDown, SSLCertExpiringSoon, HighProbeLatency)
├── docker-compose.yml           # Local sandbox running Blackbox Exporter + Prometheus
├── grafana/
│   └── dashboards/              # Starter Grafana dashboard JSON
├── k8s/                         # Kubernetes ConfigMap, Deployment, and Service manifests
├── Makefile                     # Validation, lint, test, and local stack targets
├── SECURITY.md                  # Responsible vulnerability disclosure policy
├── .gitattributes               # Cross-platform line ending normalization
├── config/
│   └── production.env.example   # Environment template for containerized deployments
├── docs/
│   └── architecture.svg         # Pure white theme architectural vector blueprint
├── scripts/
│   └── healthcheck.sh           # Daemon synthetic health verification probe
└── tests/
    └── test_validation.py       # Automated configuration and module validation suite
```

---

## ⚡ Quick Start & Verification

### Prerequisites
- Docker Engine `>= 24.0` & Docker Compose v2
- Python `>= 3.9`
- `curl`

### 1. Validate Configurations
Run the Python test suite to verify module configurations and Prometheus job mappings:
```bash
python3 -m unittest discover -s tests -p "test_*.py"
```

### 2. Launch Local Synthetics Stack
Deploy Blackbox Exporter alongside Prometheus:
```bash
docker compose up -d
```

### 3. Verify Daemon Health
Run the automated healthcheck script:
```bash
bash scripts/healthcheck.sh
```

### 4. Perform a Manual Synthetic Probe
Test an external target directly via Blackbox Exporter:
```bash
# HTTP probe against GitHub
curl "http://localhost:9115/probe?target=https://github.com&module=http_2xx"

# DNS probe against Cloudflare DNS
curl "http://localhost:9115/probe?target=1.1.1.1:53&module=dns"
```

---

## ⚙️ Prometheus Target Relabeling Pattern

Every Prometheus scrape job uses the standard relabel pattern to seamlessly route requests through the Blackbox daemon while preserving target instance identities:

```yaml
scrape_configs:
  - job_name: 'blackbox-http'
    metrics_path: /probe
    params:
      module: [http_2xx]
    static_configs:
      - targets:
          - https://api.production.internal/health
    relabel_configs:
      - source_labels: [__address__]
        target_label: __param_target
      - source_labels: [__param_target]
        target_label: instance
      - target_label: __address__
        replacement: blackbox-exporter:9115
```

---

## 🛡️ Security & Hardening Controls

- **SSRF Prevention:** Restrict target parameter inputs using Kubernetes NetworkPolicies so the Blackbox container cannot access internal link-local metadata addresses (`169.254.169.254`).
- **Minimal Capabilities:** Operates under unprivileged user `nobody:nobody` (UID 65534); Linux capability `CAP_NET_RAW` is granted exclusively for ICMP socket generation.
- **Strict TLS:** All HTTP probers enforce `insecure_skip_verify: false` to ensure expired or invalid certificates trigger immediate alerts.

---

## 📜 License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.
