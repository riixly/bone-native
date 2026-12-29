#!/usr/bin/env python3
"""The local server for the app that checks itself: python3 server.py FOLDER [--port 8399] [--can "tap leave .."]

It answers only this computer. An emulator gets here by `adb reverse tcp:8399 tcp:8399`, a simulator as it is. What the app sends at its end is written to
FOLDER/server-report.txt. `--can` is what the script beside it can do for the app, see tools/check_watch.py."""
import argparse, base64, email, email.policy, hashlib, http.server, json, pathlib, socket, struct, sys, time, urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
KINDS = {".png": "image/png", ".gif": "image/gif", ".wav": "audio/wav", ".mp4": "video/mp4"}
MOST = 20_000_000


class Answers(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 60

    def log_message(self, form, *words):
        if self.server.loud:
            sys.stderr.write(form % words + "\n")

    def give(self, data, status=200, kind="text/plain; charset=utf-8", more=()):
        data = data.encode() if isinstance(data, str) else data
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        for name, value in more:
            self.send_header(name, value)
        self.end_headers()
        if self.command != "HEAD":
            # In pieces, so that a transfer has something to tell on its way.
            for at in range(0, len(data), 65536):
                self.wfile.write(data[at:at + 65536])

    def body(self):
        if "chunked" in self.headers.get("Transfer-Encoding", "").lower():
            whole = b""
            while size := int(self.rfile.readline().split(b";")[0], 16):
                whole += self.rfile.read(size)
                self.rfile.readline()
                if len(whole) > MOST:
                    raise ValueError("too much")
            self.rfile.readline()
            return whole
        size = int(self.headers.get("Content-Length") or 0)
        if size > MOST:
            raise ValueError("too much")
        return self.rfile.read(size)

    def do_GET(self):
        at = urllib.parse.urlsplit(self.path)
        asked = dict(urllib.parse.parse_qsl(at.query))
        if at.path == "/can":
            self.give(self.server.can)
        elif at.path == "/screen":
            # What a screen reader finds on the screen now, as the phone's own tool tells it.
            seen = self.server.screen() if self.server.screen else ""
            with (self.server.folder / "screens.txt").open("a", encoding="utf-8") as kept:
                kept.write(seen + "\n\n")
            self.give(seen)
        elif at.path == "/asked":
            # How often somebody asked for the picture that is only named ahead.
            self.give(str(self.server.ahead))
        elif at.path == "/closed":
            # Android loads as soon as a refresh is planned. This one is there only once the script has closed the app.
            self.give("hello closed") if self.server.closed else self.give("not yet", 503)
        elif at.path == "/hello":
            self.give("hello \u00fcber")
        elif at.path == "/redirect":
            self.give("", 302, more=[("Location", "/hello")])
        elif at.path.startswith("/status/"):
            self.give("status " + at.path[8:], int(at.path[8:]))
        elif at.path == "/slow":
            time.sleep(min(int(asked.get("ms", 1000)), 10_000) / 1000)
            self.give("late")
        elif at.path == "/big":
            self.give(b"b" * min(int(asked.get("n", 1000)), MOST), kind="application/octet-stream")
        elif at.path == "/cut":
            # A promise, and then nothing.
            self.wfile.write(b"HTTP/1.1 200 OK\r\nContent-Length: 1000\r\n\r\nhalf")
            self.wfile.flush()
            self.connection.shutdown(socket.SHUT_RDWR)
            self.close_connection = True
        elif at.path == "/cookie":
            self.give("a cookie", more=[("Set-Cookie", "from=server; Path=/")])
        elif at.path == "/cookies":
            self.give(self.headers.get("Cookie", ""))
        elif at.path == "/ahead.png":
            self.server.ahead += 1
            self.give((HERE / "assets/mark.png").read_bytes(), kind="image/png")
        elif at.path.startswith("/file/") and (file := HERE / "assets" / pathlib.PurePosixPath(at.path).name).is_file():
            self.give(file.read_bytes(), kind=KINDS.get(file.suffix, "application/octet-stream"), more=[("Cache-Control", "no-store")])
        elif at.path == "/sock":
            self.sock()
        else:
            self.give("nothing here", 404)

    do_HEAD = do_GET

    def do_POST(self):
        data = self.body()
        at = urllib.parse.urlsplit(self.path).path
        if at == "/echo":
            self.give(f"POST {self.headers.get('x-check', '')} ".encode() + data, more=[("X-Answer", "yes")])
        elif at == "/form":
            form = email.message_from_bytes(b"Content-Type: " + self.headers["Content-Type"].encode() + b"\r\n\r\n" + data, policy=email.policy.HTTP)
            said = []
            for part in form.iter_parts():
                name, file = part.get_param("name", header="content-disposition"), part.get_filename()
                said.append(f"{name}={file + ':' if file else ''}{part.get_payload(decode=True).decode()}")
            self.give("; ".join(said))
        elif at == "/report":
            (self.server.folder / "server-report.txt").write_bytes(data)
            self.give("thanks")
        else:
            self.give("nothing here", 404)

    # ---------------------------------------------------------------- a line that stays open

    def sock(self):
        key = self.headers.get("Sec-WebSocket-Key")
        if not key:
            self.give("this wants a WebSocket", 400)
            return
        proof = base64.b64encode(hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
        self.wfile.write(f"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: {proof}\r\n\r\n".encode())
        self.close_connection = True
        while True:
            head = self.rfile.read(2)
            if len(head) < 2:
                return
            kind, size = head[0] & 15, head[1] & 127
            if size == 126:
                size = struct.unpack(">H", self.rfile.read(2))[0]
            elif size == 127:
                size = struct.unpack(">Q", self.rfile.read(8))[0]
            if not head[1] & 128 or size > MOST:
                return
            mask = self.rfile.read(4)
            data = bytes(b ^ mask[i % 4] for i, b in enumerate(self.rfile.read(size)))
            if kind == 8:
                self.frame(8, data[:2])
                return
            if kind == 9:
                self.frame(10, data)
            elif kind == 1 and data == b"please close":
                self.frame(8, struct.pack(">H", 1000) + b"bye")
                self.rfile.read(2)
                return
            elif kind == 1 and data == b"please cut":
                self.connection.shutdown(socket.SHUT_RDWR)
                return
            elif kind in (1, 2):
                self.frame(kind, data)

    def frame(self, kind, data):
        size = bytes([len(data)]) if len(data) < 126 else b"\x7e" + struct.pack(">H", len(data))
        self.wfile.write(bytes([128 | kind]) + size + data)
        self.wfile.flush()


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = sys.platform != "win32"

    def handle_error(self, request, client):
        # The app cuts lines on purpose.
        if self.loud:
            super().handle_error(request, client)


def start(folder, port=8399, can="", loud=False, screen=None):
    server = Server(("127.0.0.1", port), Answers)
    server.folder, server.can, server.loud, server.screen = pathlib.Path(folder), can, loud, screen
    server.closed, server.ahead = False, 0
    server.folder.mkdir(parents=True, exist_ok=True)
    return server


if __name__ == "__main__":
    ask = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ask.add_argument("folder")
    ask.add_argument("--port", type=int, default=8399)
    ask.add_argument("--can", default="alone")
    said = ask.parse_args()
    print(f"http://localhost:{said.port}", flush=True)
    try:
        start(said.folder, said.port, said.can, True).serve_forever()
    except KeyboardInterrupt:
        pass
