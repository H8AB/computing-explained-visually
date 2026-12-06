"""A closed release demonstration: standard library, synthetic facts, loopback only."""
import argparse
from contextlib import contextmanager
import hashlib
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading
from urllib.parse import urlsplit


HERE = Path(__file__).resolve().parent
PACKAGE_FILES = ("service.py", "releases.json")
ORDER = {"order_id": "O15", "status": "shipped", "updated_at": "2026-12-01T10:00:00Z"}


class App:
    def __init__(self, release="v1"):
        self.releases = json.loads((HERE / "releases.json").read_text(encoding="utf-8"))
        self.lock = threading.Lock()
        self.logs = []
        self.release = "v1"
        self.select_release(release)

    def select_release(self, release):
        if release not in self.releases:
            raise ValueError("unknown release; select v1 or v2")
        with self.lock:
            self.release = release

    def response(self, path):
        # The release and its corresponding label are one coherent snapshot.
        with self.lock:
            release = self.release
            if path == "/health":
                status, route, body = 200, "/health", {"ok": True, "release": release}
            elif path == "/orders/O15":
                status, route = 200, "/orders/{id}"
                body = dict(ORDER, release=release, label=self.releases[release]["label"])
            else:
                status, route, body = 404, "<unmatched>", {"error": "not_found", "release": release}
            # Allowlist fields: no raw URL, query, headers, email, token or client address.
            self.logs.append({"method": "GET", "route": route, "status": status, "release": release})
            return status, body


def handler_for(app):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            # BaseHTTPRequestHandler otherwise logs a raw request line.
            pass

        def do_GET(self):
            status, body = app.response(urlsplit(self.path).path)
            encoded = json.dumps(body, sort_keys=True).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)
    return Handler


@contextmanager
def running(app):
    """Bind an OS-selected ephemeral port on IPv4 loopback; always close it."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler_for(app))
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
    thread.start()
    try:
        yield server.server_address
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def request(address, path, headers=None):
    connection = HTTPConnection(address[0], address[1], timeout=2)
    try:
        connection.request("GET", path, headers=headers or {})
        response = connection.getresponse()
        return response.status, json.loads(response.read().decode("utf-8"))
    finally:
        connection.close()


def build_package(output):
    """Create a fresh teaching bundle. A digest detects changes, not publisher identity."""
    output = Path(output)
    output.mkdir(parents=False, exist_ok=False)
    hashes = {}
    for name in PACKAGE_FILES:
        data = (HERE / name).read_bytes()
        (output / name).write_bytes(data)
        hashes[name] = hashlib.sha256(data).hexdigest()
    manifest = {"format": 1, "python_minimum": "3.9", "sha256": hashes}
    (output / "manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return output


def verify_package(output):
    output = Path(output)
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    hashes = manifest.get("sha256", {})
    if manifest.get("format") != 1 or set(hashes) != set(PACKAGE_FILES):
        raise ValueError("unexpected package manifest")
    for name in PACKAGE_FILES:
        if hashlib.sha256((output / name).read_bytes()).hexdigest() != hashes[name]:
            raise ValueError("package digest mismatch: " + name)
    return True


def demo():
    app = App()
    with running(app) as address:
        for version in ("v1", "v2", "v1"):
            app.select_release(version)
            code, health = request(address, "/health")
            print("health", code, health["release"], "ok=" + str(health["ok"]).lower())
            code, order = request(address, "/orders/O15?email=ana@example.invalid", {"Authorization": "Bearer MOCK-TOKEN"})
            print("order", code, order["release"], order["order_id"], order["status"], "label=" + order["label"])
    print("logs", len(app.logs), "allowlisted fields; no query or authorization header")
    print("rollback selects v1; no business event was undone")
    print("loopback HTTP only; no Docker or public deployment tested")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, help="create a bundle in a NEW directory")
    args = parser.parse_args()
    if args.package is not None:
        build_package(args.package)
        verify_package(args.package)
        print("package created and digests verified")
    else:
        demo()
