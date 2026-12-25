"""Offline tests for the bundled VULCAN demo lab (no engine needed)."""

import base64
import os
import socket
import subprocess
import sys
import time
import unittest
import urllib.error
import urllib.request

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAB = os.path.join(REPO_ROOT, "demo", "lab_server.py")


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class DemoLabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.port = free_port()
        cls.proc = subprocess.Popen(
            [sys.executable, LAB, "--port", str(cls.port)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        deadline = time.time() + 5
        stream = cls.proc.stdout
        assert stream is not None
        while time.time() < deadline:
            line = stream.readline()
            if "LAB READY" in line:
                break
            if cls.proc.poll() is not None:
                raise RuntimeError("lab server exited early: %s" % line)
        else:
            cls.proc.kill()
            raise RuntimeError("lab server did not become ready")

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        try:
            cls.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cls.proc.kill()
        if cls.proc.stdout:
            cls.proc.stdout.close()

    def url(self):
        return "http://127.0.0.1:%d/" % self.port

    def test_no_auth_returns_401_with_challenge(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(self.url(), timeout=5)
        self.assertEqual(ctx.exception.code, 401)
        self.assertIn("Basic", ctx.exception.headers.get("WWW-Authenticate", ""))

    def test_default_credentials_return_200(self):
        token = base64.b64encode(b"admin:admin").decode()
        req = urllib.request.Request(self.url(), headers={"Authorization": "Basic " + token})
        with urllib.request.urlopen(req, timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            self.assertIn(b"admin console", resp.read())

    def test_wrong_password_returns_401(self):
        token = base64.b64encode(b"admin:wrong").decode()
        req = urllib.request.Request(self.url(), headers={"Authorization": "Basic " + token})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 401)


if __name__ == "__main__":
    unittest.main()
