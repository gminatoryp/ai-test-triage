"""A small gateway that sits between the tests and the store in every captured run.

It passes requests through, and can also be slow or drop connections. Healthy runs
use it too, so its presence says nothing about the cause of a failure.
"""

import http.client
import itertools
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SKIPPED_HEADERS = {"connection", "transfer-encoding", "keep-alive"}


def start_gateway(port: int, store_port: int, delay_seconds: float = 0, drop_every: int = 0) -> ThreadingHTTPServer:
    request_numbers = itertools.count(1)

    class Handler(BaseHTTPRequestHandler):
        def forward(self):
            if drop_every and next(request_numbers) % drop_every == 0:
                self.close_connection = True
                return  # close without answering
            time.sleep(delay_seconds)

            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            store = http.client.HTTPConnection("127.0.0.1", store_port, timeout=10)
            try:
                store.request(self.command, self.path, body, dict(self.headers))
                response = store.getresponse()
                status, headers, content = response.status, response.getheaders(), response.read()
            except OSError:
                status, headers, content = 502, [("Content-Type", "text/plain")], b"Bad Gateway"
            finally:
                store.close()

            try:
                self.send_response_only(status)
                for name, value in headers:
                    if name.lower() not in SKIPPED_HEADERS | {"content-length"}:
                        self.send_header(name, value)
                if status != 204:
                    self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            except (BrokenPipeError, ConnectionResetError):
                pass  # the test gave up waiting

        do_GET = do_POST = do_DELETE = forward

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
