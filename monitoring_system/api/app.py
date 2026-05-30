from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from monitoring_system.registry.metadata_registry import LocalMetadataRegistry


class DashboardHandler(BaseHTTPRequestHandler):
    registry = LocalMetadataRegistry(".monitoring_registry")

    def do_GET(self) -> None:
        if self.path == "/health":
            self._json({"status": "ok", "service": "intelligent-monitoring-system"})
            return
        if self.path == "/runs/latest":
            self._json(self.registry.latest_run() or {"message": "No run found"})
            return
        self._json({"error": "not_found"}, status=404)

    def _json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    server = HTTPServer(("127.0.0.1", 8080), DashboardHandler)
    print("Dashboard API running on http://127.0.0.1:8080")
    server.serve_forever()


if __name__ == "__main__":
    main()

