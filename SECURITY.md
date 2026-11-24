# Security Policy

## Supported Versions

The following versions of this project are currently supported with security updates:

| Version | Supported          |
| ------- | ------------------ |
| 1.x.x   | :white_check_mark: |
| < 1.0.0 | :x:                |

## Reporting a Vulnerability

We take the security of our synthetic monitoring infrastructure seriously. If you discover a vulnerability or security flaw, please report it responsibly.

### Disclosure Process

1. **Private Reporting**: Please **DO NOT** file a public GitHub issue. Send your vulnerability report directly via email to **[tayyabmasood911@gmail.com](mailto:tayyabmasood911@gmail.com)** with the subject line `[SECURITY] blackbox-exporter-synthetic-monitoring Vulnerability`.
2. **Details to Include**:
   - Description of the vulnerability and attack vector.
   - Exact steps or minimal proof-of-concept (PoC) to reproduce.
   - Affected prober modules or scrape configuration.
   - Proposed mitigation or remediation patch if available.
3. **Response Timelines**:
   - **Initial Acknowledgement**: Within 24 hours.
   - **Triage & Assessment**: Within 72 hours.
   - **Remediation & Advisory Release**: Coordinated fix within 14 business days.

## Security Controls & Best Practices

- **Network Isolation & SSRF Prevention**: Blackbox Exporter instances must be scoped via network policies to prevent arbitrary egress probes to sensitive cloud metadata services (`169.254.169.254`).
- **TLS Validation**: Production probes enforce strict certificate validation (`insecure_skip_verify: false`) and monitor SSL certificate expiration horizons.
- **Least-Privilege Execution**: Container runs with non-root privileges (`nobody:nobody`, UID 65534) and Linux capabilities restricted to `CAP_NET_RAW` solely for ICMP probes.

## Safe Harbor

We consider security research conducted in good faith under this policy to be authorized. We will not pursue legal action against researchers who adhere to responsible disclosure principles.
