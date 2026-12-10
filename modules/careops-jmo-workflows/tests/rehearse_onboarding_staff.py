"""Serve the fictional staff rehearsal on loopback using the exact two solution ZIPs."""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
from urllib.parse import parse_qs, urlsplit

from clinician_onboarding.handoff import HandoffError
from tests.onboarding_staff_fixture import StaffRehearsal

ASSETS = Path(__file__).resolve().parents[1] / "clinician_onboarding"
PAGES = {
    "/": ("staff.html", "text/html; charset=utf-8"),
    "/staff.js": ("staff.js", "text/javascript; charset=utf-8"),
}


class RehearsalServer(ThreadingHTTPServer):
    def __init__(self, port, session):
        super().__init__(("127.0.0.1", port), RehearsalHandler)
        self.host = f"127.0.0.1:{self.server_port}"
        self.session = session
        self.lock = Lock()


class RehearsalHandler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        return  # Keep fictional request details out of access logs.

    def reply(self, status, data, media="application/json"):
        if media == "application/json":
            data = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", media)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(data)

    def check_target(self, *, write=False):
        if self.headers.get("Host") != self.server.host:
            raise PermissionError("Use the exact local rehearsal URL.")
        if write and self.headers.get("Origin") != "http://" + self.server.host:
            raise PermissionError("Submit from the local staff rehearsal.")

    def handle_error(self, exc):
        if isinstance(exc, PermissionError):
            self.reply(403, {"error": str(exc)})
        elif isinstance(exc, HandoffError):
            self.reply(400, {"error": str(exc)})
        else:
            self.reply(400, {"error": "Check the selected case and required form values."})

    def do_GET(self):
        try:
            self.check_target()
            target = urlsplit(self.path)
            if target.path in PAGES:
                filename, media = PAGES[target.path]
                self.reply(200, (ASSETS / filename).read_bytes(), media)
                return
            if target.path not in ("/api/case", "/evidence"):
                self.reply(404, {"error": "Rehearsal page unavailable."})
                return
            query = parse_qs(target.query)
            (persona,) = query["persona"]
            with self.server.lock:
                if target.path == "/api/case":
                    self.reply(200, self.server.session.visible_state(persona))
                    return
                (item,) = query["id"]
                (version,) = query["version"]
                pdf = self.server.session.pdf(persona, int(item), version)
            self.reply(200, pdf, "application/pdf")
        except (PermissionError, ValueError, KeyError, TypeError) as exc:
            self.handle_error(exc)

    def close_exception(self, persona, request):
        if request["policy"] not in ("allow", "block"):
            raise HandoffError("Select the fictional connector policy.")
        session = self.server.session
        allow_http = session.target.http_allowed
        session.target.http_allowed = request["policy"] == "allow"
        try:
            return session.close(persona, request["id"], request["version"], request["reason"])
        finally:
            session.target.http_allowed = allow_http

    def do_POST(self):
        try:
            self.check_target(write=True)
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 24_000 or self.headers.get_content_type() != "application/json":
                raise HandoffError("Submit one request from the staff form.")
            body = json.loads(self.rfile.read(length))
            persona = body["persona"]
            session = self.server.session
            with self.server.lock:
                if self.path == "/api/request":
                    result = session.submit(persona, body["action"], body["expected"], body.get("review"))
                elif self.path == "/api/close":
                    result = self.close_exception(persona, body)
                elif self.path == "/api/change":
                    result = session.change_pdf(persona, body["kind"])
                elif self.path == "/api/advance":
                    result = session.advance(persona, body["kind"], body["expected"])
                else:
                    self.reply(404, {"error": "Rehearsal operation unavailable."})
                    return
            self.reply(200, result)
        except (PermissionError, ValueError, KeyError, TypeError) as exc:
            self.handle_error(exc)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--onboarding-zip", type=Path, required=True)
    parser.add_argument("--casework-zip", type=Path, required=True)
    parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args()
    with TemporaryDirectory(prefix="jmo-staff-rehearsal-") as temporary:
        demo = StaffRehearsal(Path(temporary), args.onboarding_zip, args.casework_zip)
        with RehearsalServer(args.port, demo) as server:
            print(f"http://{server.host}/", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
