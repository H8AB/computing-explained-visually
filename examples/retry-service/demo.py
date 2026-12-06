"""Observe a lost HTTP response and a deduplicated retry on loopback only.

In-memory teaching server, not a production order or exactly-once system.
"""
from contextlib import contextmanager
from http.client import HTTPConnection, RemoteDisconnected
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import argparse
import socket
from threading import Event, Lock, Thread
from time import perf_counter, sleep


class Service(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self, failure="disconnect"):
        super().__init__(("127.0.0.1", 0), Handler)
        self.receipts = {}
        self.orders = []
        self.events = []
        self.drop_first_response = True
        self.state_lock = Lock()
        self.failure = failure
        self.response_delay_s = 0.15
        self.first_commit = Event()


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
            self.server.first_commit.set()
            drop = self.server.drop_first_response
            self.server.drop_first_response = False
        if drop:
            if self.server.failure == 'timeout':
                self.server.events.append('response delayed after commit')
                sleep(self.server.response_delay_s)
                try:
                    return self.respond(201, result)
                except (BrokenPipeError, ConnectionResetError):
                    return  # The caller may already have closed its timed-out socket.
            self.server.events.append("response deliberately dropped after commit")
            self.close_connection = True
            self.connection.shutdown(socket.SHUT_RDWR)
            self.connection.close()
            return
        self.respond(201, result)


@contextmanager
def running_service(failure="disconnect"):
    if failure not in ('disconnect', 'timeout'):
        raise ValueError('Unknown teaching failure mode')
    server = Service(failure)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try: yield server
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def submit(server, key="demo-001", body=None, timeout=2):
    if body is None: body = {"product": "notebook", "quantity": 1}
    connection = HTTPConnection("127.0.0.1", server.server_port, timeout=timeout)
    try:
        connection.request("POST", "/orders", json.dumps(body),
                           {"Content-Type": "application/json", "Idempotency-Key": key})
        response = connection.getresponse()
        return response.status, json.loads(response.read())
    finally: connection.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--failure', choices=['disconnect', 'timeout'], default='disconnect')
    parser.add_argument('--timing', action='store_true')
    args = parser.parse_args()
    timeout = 0.03 if args.failure == 'timeout' else 2
    with running_service(args.failure) as server:
        start = perf_counter()
        try: submit(server, timeout=timeout)
        except (RemoteDisconnected, ConnectionResetError):
            print("First attempt: no response; outcome unknown to client")
        except (TimeoutError, socket.timeout):
            print('First attempt: timeout; outcome unknown to client')
        first_ms = (perf_counter()-start)*1000
        start = perf_counter()
        status, receipt = submit(server)
        retry_ms = (perf_counter()-start)*1000
        print(f"Retry: HTTP {status}, {receipt['order_id']}")
        print(f"Orders created: {len(server.orders)}")
        for event in server.events: print("SERVER: " + event)
        if args.timing:
            print(json.dumps({'failure_mode': args.failure,
                              'client_timeout_s': timeout,
                              'server_delay_s': server.response_delay_s if args.failure == 'timeout' else 0,
                              'first_attempt_elapsed_ms': first_ms,
                              'retry_elapsed_ms': retry_ms,
                              'note': 'One loopback observation, not an SLO or a benchmark.'}))


if __name__ == "__main__": main()
