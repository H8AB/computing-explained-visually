"""Observe a lost HTTP response and a deduplicated retry on loopback only.

In-memory teaching server, not a production order or exactly-once system.
"""
from contextlib import contextmanager
from http.client import HTTPConnection, RemoteDisconnected
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import socket
from threading import Lock, Thread


class Service(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self):
        super().__init__(("127.0.0.1", 0), Handler)
        self.receipts = {}
        self.orders = []
        self.events = []
        self.drop_first_response = True
        self.state_lock = Lock()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args): pass

    def respond(self, status, body):
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/orders": return self.respond(404, {"error": "not found"})
        key = self.headers.get("Idempotency-Key", "").strip()
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not key or not 0 < length <= 4096: raise ValueError("invalid request")
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict) or set(body) != {"product", "quantity"}:
                raise ValueError("invalid fields")
            if not isinstance(body['product'], str) or not body['product'].strip():
                raise ValueError("invalid product")
            if type(body['quantity']) is not int or not 0 < body['quantity'] <= 100:
                raise ValueError("invalid quantity")
        except (ValueError, TypeError, json.JSONDecodeError):
            return self.respond(400, {"error": "invalid request"})
        with self.server.state_lock:
            previous = self.server.receipts.get(key)
            if previous:
                if previous['request'] != body:
                    return self.respond(409, {"error": "key already used for different input"})
                self.server.events.append("retry: reused " + previous['result']['order_id'])
                return self.respond(200, previous['result'])
            result = {"order_id": f"order-{len(self.server.orders)+1}"}
            self.server.orders.append(body)
            self.server.receipts[key] = {"request": body, "result": result}
            self.server.events.append("committed " + result['order_id'])
            drop = self.server.drop_first_response
            self.server.drop_first_response = False
        if drop:
            self.server.events.append("response deliberately dropped after commit")
            self.close_connection = True
            self.connection.shutdown(socket.SHUT_RDWR)
            self.connection.close()
            return
        self.respond(201, result)


@contextmanager
def running_service():
    server = Service()
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try: yield server
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def submit(server, key="demo-001", body=None):
    if body is None: body = {"product": "notebook", "quantity": 1}
    connection = HTTPConnection("127.0.0.1", server.server_port, timeout=2)
    try:
        connection.request("POST", "/orders", json.dumps(body),
                           {"Content-Type": "application/json", "Idempotency-Key": key})
        response = connection.getresponse()
        return response.status, json.loads(response.read())
    finally: connection.close()


def main():
    with running_service() as server:
        try: submit(server)
        except (RemoteDisconnected, ConnectionResetError):
            print("First attempt: no response; outcome unknown to client")
        status, receipt = submit(server)
        print(f"Retry: HTTP {status}, {receipt['order_id']}")
        print(f"Orders created: {len(server.orders)}")
        for event in server.events: print("SERVER: " + event)


if __name__ == "__main__": main()
