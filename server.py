"""NecroOps Skeleton HTTP Control Plane Server (zero external dependencies)."""

from __future__ import annotations

import json
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from core.skeleton_engine import SkeletonEngine

BASE_DIR = Path(__file__).resolve().parent
PACKS_DIR = BASE_DIR / "packs"
WEB_DIR = BASE_DIR / "web"


class NecroHandler(BaseHTTPRequestHandler):
    engine_ref: SkeletonEngine
    lock_ref: threading.Lock

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(self, code: int, payload: dict[str, Any]) -> None:
        raw = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            html = (WEB_DIR / "index.html").read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        if path == "/api/state":
            with self.lock_ref:
                self._send_json(HTTPStatus.OK, self.engine_ref.snapshot())
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        body = self._read_json()

        if path == "/api/pack":
            pack_id = str(body.get("pack_id", ""))
            with self.lock_ref:
                try:
                    self.engine_ref.switch_pack(pack_id)
                except KeyError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                self._send_json(HTTPStatus.OK, self.engine_ref.snapshot())
            return

        if path == "/api/evaluate":
            pack_id = body.get("pack_id")
            sample_id = body.get("sample_id")
            with self.lock_ref:
                try:
                    pid = str(pack_id or self.engine_ref.active_pack_id)
                    if pid not in self.engine_ref.packs:
                        raise KeyError(f"Unknown pack_id: {pid}")
                    if sample_id:
                        samples = {s["id"]: s["payload"] for s in self.engine_ref.packs[pid]["samples"]}
                        if sample_id not in samples:
                            self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"Unknown sample_id: {sample_id}"})
                            return
                        payload = dict(samples[sample_id])
                    else:
                        payload = dict(body.get("payload") or {})
                    result = self.engine_ref.evaluate(payload, pack_id=pid)
                    snap = self.engine_ref.snapshot()
                except KeyError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
            self._send_json(HTTPStatus.OK, {"result": result, "state": snap})
            return

        if path == "/api/reset":
            with self.lock_ref:
                self.engine_ref.reset()
                self._send_json(HTTPStatus.OK, self.engine_ref.snapshot())
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})


def create_server(host: str = "127.0.0.1", port: int = 8409, engine: SkeletonEngine | None = None) -> ThreadingHTTPServer:
    eng = engine or SkeletonEngine(PACKS_DIR)
    lock = threading.Lock()
    handler_cls = type("BoundNecroHandler", (NecroHandler,), {"engine_ref": eng, "lock_ref": lock})
    return ThreadingHTTPServer((host, port), handler_cls)


def run_server(host: str = "127.0.0.1", port: int = 8409) -> None:
    srv = create_server(host, port)
    print(f"NecroOps Skeleton running at http://{host}:{port}")
    srv.serve_forever()


if __name__ == "__main__":
    run_server()
