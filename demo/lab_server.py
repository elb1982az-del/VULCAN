#!/usr/bin/env python3
"""Tiny local practice lab for VULCAN demos.

A loopback-only HTTP Basic login page with a deliberately lazy password
(username: admin, password: admin) so the demo can show a real default-credential
run on your own machine. Nothing listens on any external interface.

Usage:
    python3 demo/lab_server.py [--port 8081] [--log /tmp/vulcan-lab.log]
"""
import argparse
import base64
import http.server
import socketserver
import sys
import threading
import time

USER = "admin"
PASSWORD = "admin"


def make_handler(log_path):
    class Handler(http.server.BaseHTTPRequestHandler):
        def _authorized(self):
            auth = self.headers.get("Authorization", "")
            if not auth.startswith("Basic "):
                return False
            try:
                decoded = base64.b64decode(auth[6:]).decode("utf-8", "replace")
                user, pwd = decoded.split(":", 1)
            except Exception:
                return False
            return user == USER and pwd == PASSWORD

        def do_GET(self):
            ok = self._authorized()
            auth = self.headers.get("Authorization", "")
            if log_path:
                try:
                    with open(log_path, "a", encoding="utf-8") as fh:
                        fh.write("%.6f %s %s auth=%r -> %d\n" % (
                            time.time(), self.client_address[0], self.path,
                            auth[:40], 200 if ok else 401))
                except OSError:
                    pass
            if not ok:
                self.send_response(401)
                self.send_header("WWW-Authenticate", 'Basic realm="VULCAN local lab"')
                self.end_headers()
                self.wfile.write(b"login required")
            else:
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(b"admin console: welcome back")

        def log_message(self, format, *args):
            pass

    return Handler


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main(argv=None):
    ap = argparse.ArgumentParser(description="VULCAN local practice login (loopback only)")
    ap.add_argument("--port", type=int, default=8081)
    ap.add_argument("--log", default="")
    args = ap.parse_args(argv)

    server = ReusableTCPServer(("127.0.0.1", args.port), make_handler(args.log))
    port = server.server_address[1]
    print("LAB READY http://127.0.0.1:%d/ (user %s / pass %s)" % (port, USER, PASSWORD), flush=True)

    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
