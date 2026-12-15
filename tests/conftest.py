"""Local provider fixtures with bounded startup and teardown."""

import json
from contextlib import contextmanager
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import parse_qs, urlsplit

import pytest


@dataclass
class SportScoreServer:
    url: str
    routes: dict[tuple[str, str], tuple[int, object, dict[str, str]]] = field(default_factory=dict)
    requests: list[tuple[str, dict[str, list[str]]]] = field(default_factory=list)

    def respond(self, endpoint, slug, payload, *, status=200, headers=None):
        self.routes[endpoint, slug] = (status, payload, headers or {})


@contextmanager
def serve_sportscore():
    state = SportScoreServer("")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urlsplit(self.path)
            query = parse_qs(parsed.query)
            state.requests.append((parsed.path, query))
            endpoint = parsed.path.rstrip("/").rsplit("/", 1)[-1]
            slug = query.get("slug", [""])[0]
            status, payload, headers = state.routes.get(
                (endpoint, slug), (404, {"error": "Unknown fixture route"}, {})
            )
            body = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            for key, value in headers.items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, _format, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    state.url = f"http://127.0.0.1:{server.server_port}"
    thread = Thread(
        target=server.serve_forever,
        kwargs={"poll_interval": 0.02},
        name=f"sportscore-test-server-{server.server_port}",
    )
    try:
        thread.start()
        yield state
    finally:
        if thread.is_alive():
            server.shutdown()
        server.server_close()
        if thread.ident is not None:
            thread.join(timeout=5)
        if thread.is_alive():
            raise RuntimeError("SportScore test server did not stop")


@pytest.fixture
def sportscore_server(monkeypatch):
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    with serve_sportscore() as server:
        yield server
