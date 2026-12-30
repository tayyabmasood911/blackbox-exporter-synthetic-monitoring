import os
import unittest
import yaml

class TestBlackboxMonitoringConfig(unittest.TestCase):
    def test_core_files_exist(self):
        required_files = [
            "README.md",
            "Makefile",
            "SECURITY.md",
            ".gitattributes",
            ".github/workflows/ci.yml",
            "scripts/healthcheck.sh",
            "config/production.env.example",
            "config.yml",
            "blackbox.yml",
            "prometheus.yml",
            "alert.rules.yml",
            "docker-compose.yml",
            "grafana/dashboards/blackbox-starter.json",
            "k8s/configmap.yaml",
            "k8s/deployment.yaml",
            "k8s/service.yaml",
            "docs/architecture.svg"
        ]
        for file_path in required_files:
            self.assertTrue(os.path.exists(file_path), f"Missing required file: {file_path}")

    def test_blackbox_modules_exist(self):
        with open("config.yml", "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        
        self.assertIn("modules", config)
        modules = config["modules"]
        self.assertIn("http_2xx", modules)
        self.assertIn("tcp_connect", modules)
        self.assertIn("dns", modules)
        self.assertIn("icmp", modules)

        # Validate prober types
        self.assertEqual(modules["http_2xx"]["prober"], "http")
        self.assertEqual(modules["tcp_connect"]["prober"], "tcp")
        self.assertEqual(modules["dns"]["prober"], "dns")
        self.assertEqual(modules["icmp"]["prober"], "icmp")

    def test_prometheus_scrape_configs(self):
        with open("prometheus.yml", "r", encoding="utf-8") as f:
            prom_config = yaml.safe_load(f)
        
        self.assertIn("scrape_configs", prom_config)
        jobs = {job["job_name"] for job in prom_config["scrape_configs"]}
        self.assertIn("blackbox-http", jobs)
        self.assertIn("blackbox-tcp", jobs)
        self.assertIn("blackbox-dns", jobs)
        self.assertIn("blackbox-icmp", jobs)

    def test_alert_rules_defined(self):
        with open("alert.rules.yml", "r", encoding="utf-8") as f:
            rules_doc = yaml.safe_load(f)
        alerts = {
            r["alert"]
            for g in rules_doc.get("groups", [])
            for r in g.get("rules", [])
        }
        self.assertIn("EndpointDown", alerts)
        self.assertIn("SSLCertExpiringSoon", alerts)
        self.assertIn("HighProbeLatency", alerts)

    def test_grafana_dashboard_and_k8s_manifests(self):
        import json
        with open("grafana/dashboards/blackbox-starter.json", "r", encoding="utf-8") as f:
            dash = json.load(f)
        self.assertIn("panels", dash)
        for fname in ["configmap.yaml", "deployment.yaml", "service.yaml"]:
            with open(os.path.join("k8s", fname), "r", encoding="utf-8") as f:
                doc = yaml.safe_load(f)
            self.assertIn("apiVersion", doc)
            self.assertIn("kind", doc)

    def test_architecture_diagram_white_theme(self):
        with open("docs/architecture.svg", "r", encoding="utf-8") as f:
            svg = f.read()
        self.assertIn('fill="#ffffff"', svg, "Must have pure white background")
        self.assertIn("Blackbox Exporter", svg)

if __name__ == "__main__":
    unittest.main()
