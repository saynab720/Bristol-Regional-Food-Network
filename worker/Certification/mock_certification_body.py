"""Simulated external Organic Certification Body (separate service).

Run:  python mock_certification_body.py        (listens on http://localhost:8000)
API:  POST /verify  body {"certificateNumber": "ORG-123456"}
      200 {"verificationStatus": "VERIFIED"|"NOT_VERIFIED", "verificationReason": "..."}
      503 {"error": "service unavailable"}   (simulated outage)
Stopping this process is itself an outage: the worker gets 'connection refused'.
Uses the same rules as certification_logic.py. This is a simulation, not a real control body.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from certification_logic import CertificationServiceUnavailable, verify_certificate


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/verify":
            return self._send(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._send(400, {"error": "invalid JSON"})
        try:
            result = verify_certificate(payload.get("certificateNumber", ""))
        except CertificationServiceUnavailable:
            return self._send(503, {"error": "service unavailable"})
        self._send(200, result)

    def log_message(self, fmt, *args):  # keep certificate numbers out of console logs
        print("%s %s" % (self.command, self.path))


def make_server(port=8000):
    return HTTPServer(("localhost", port), Handler)


if __name__ == "__main__":
    server = make_server()
    print("Simulated certification body on http://localhost:8000  (Ctrl+C to stop)")
    server.serve_forever()
