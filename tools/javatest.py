"""Tries Android's side of the internet on a Windows PC with a Java of its own (a JDK, 64 bits):

    python tools/javatest.py PATH/TO/bin/server/jvm.dll

It starts servers that answer well, badly, slowly or not at all, and lets bench/java ask them. Nothing of it gets into an app."""
import base64, hashlib, os, pathlib, shutil, socket, socketserver, ssl, struct, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

root = pathlib.Path(__file__).resolve().parent.parent
out = root / "build/java"
out.mkdir(parents=True, exist_ok=True)
exe = out / "javabench.exe"
JVM = sys.argv[1]


class Server(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_):
        pass

    def answer(self, status, body, kind="text/plain"):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/ok":
            self.answer(200 if self.headers["X-Bone"] == "yes" else 400, b"hello")
        elif self.path == "/none":
            self.answer(404, b"nothing here")
        elif self.path == "/empty":
            self.send_response(204)
            self.end_headers()
        elif self.path == "/big":
            self.answer(200, bytes(5_000_000), "image/png")
        elif self.path == "/never":
            time.sleep(8)
        elif self.path == "/break":
            self.send_response(200)
            self.send_header("Content-Length", "1000")
            self.end_headers()
            self.wfile.write(b"only this")
            self.wfile.flush()
            self.connection.shutdown(socket.SHUT_RDWR)
        elif self.path == "/away":
            self.send_response(302)
            self.send_header("Location", "/ok")
            self.send_header("Content-Length", "0")
            self.end_headers()

    def do_POST(self):
        self.answer(201, self.rfile.read(int(self.headers["Content-Length"])))


class Lines(socketserver.BaseRequestHandler):
    """A WebSocket server whose manners depend on the path."""

    def handle(self):
        file = self.request.makefile("rb")
        path = file.readline().split()[1].decode()
        head = {}
        while (line := file.readline().strip()):
            name, value = line.decode().split(":", 1)
            head[name.lower()] = value.strip()
        proof = base64.b64encode(hashlib.sha1((head["sec-websocket-key"] + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
        if path == "/web":
            return self.request.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nhi")
        if path == "/proof":
            proof = "AAAA" + proof[4:]
        answer = f"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: {proof}\r\n"
        if "sec-websocket-protocol" in head:
            answer += f"Sec-WebSocket-Protocol: {head['sec-websocket-protocol']}\r\n"
        self.begin = (answer + "\r\n").encode()
        if path == "/parts":
            # The greeting and the first frames in one go, then one byte after the other.
            self.request.sendall(self.begin + frame(b"one") + frame(b"Gr\xc3", 0x01) + frame(b"beat", 0x89))
            for byte in frame(b"\xbc\xc3\x9fe", 0x80) + frame(struct.pack(">H", 4001) + b"enough", 0x88):
                self.request.sendall(bytes([byte]))
                time.sleep(0.002)
            return time.sleep(0.5)
        self.request.sendall(self.begin)
        if path == "/drop":
            return
        if path == "/masked":
            self.request.sendall(b"\x81\x81abcdx")
            return time.sleep(1)
        if path == "/endless":
            self.request.sendall(b"\x81\x7f" + struct.pack(">Q", 1 << 40))
            return time.sleep(1)
        while True:
            first, second = file.read(2)
            size = second & 127
            if size > 125:
                size = struct.unpack(">H" if size == 126 else ">Q", file.read(2 if size == 126 else 8))[0]
            assert second & 128, "the client must mask"
            mask = file.read(4)
            data = bytes(b ^ mask[i % 4] for i, b in enumerate(file.read(size)))
            self.request.sendall(frame(data, first))
            if first & 15 == 8:
                return


def frame(data, first=0x81):
    size = bytes([len(data)]) if len(data) < 126 else b"\x7e" + struct.pack(">H", len(data)) if len(data) < 65536 else b"\x7f" + struct.pack(">Q", len(data))
    return bytes([first]) + size + data


def run(*args, wait=60, trust=False):
    env = dict(os.environ)
    if trust:
        env["JAVA_TOOL_OPTIONS"] = f"-Djavax.net.ssl.trustStore={out / 'trust.p12'} -Djavax.net.ssl.trustStorePassword=bone-test"
    try:
        r = subprocess.run([str(exe), JVM, *map(str, args)], capture_output=True, timeout=wait, stdin=subprocess.DEVNULL, env=env)
    except subprocess.TimeoutExpired:
        return "it did not end"
    return (r.stdout + r.stderr).decode("utf-8", "replace").strip()


def build():
    """Blood wants a workspace that names the package, so for a moment there is another one."""
    kept = {name: (root / name).read_bytes() for name in ("workspace.blood", "package.lock")}
    b = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(root / "b.ps1")]
    try:
        (root / "workspace.blood").write_text('Workspace { members: ["bone", "bench/java"] }\n')
        for args in (["pkg", "lock"], ["build", "bench/java", "-o", "build/java/javabench.exe"]):
            r = subprocess.run(b + args, cwd=root, capture_output=True, text=True, stdin=subprocess.DEVNULL)
            if r.returncode:
                sys.exit(r.stdout + r.stderr)
    finally:
        for name, text in kept.items():
            (root / name).write_bytes(text)


def certificate():
    """One for localhost that nobody has signed."""
    subprocess.run([shutil.which("openssl") or "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2", "-subj", "/CN=localhost",
                    "-addext", "subjectAltName=DNS:localhost", "-keyout", str(out / "key.pem"), "-out", str(out / "cert.pem")], check=True, capture_output=True)
    (out / "trust.p12").unlink(missing_ok=True)
    subprocess.run([str(pathlib.Path(JVM).parent.parent / "keytool"), "-importcert", "-noprompt", "-alias", "bone", "-file", str(out / "cert.pem"),
                    "-keystore", str(out / "trust.p12"), "-storetype", "PKCS12", "-storepass", "bone-test"], check=True, capture_output=True)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(out / "cert.pem", out / "key.pem")
    return context


class Quiet(ThreadingHTTPServer):
    def handle_error(self, *_):
        """Clients that go away in the middle are part of the test."""


class QuietLines(socketserver.ThreadingTCPServer):
    handle_error = Quiet.handle_error


def serve(secure=None, kind=Quiet, handler=Server):
    server = kind(("127.0.0.1", 0), handler)
    server.daemon_threads = True
    if secure:
        server.socket = secure.wrap_socket(server.socket, server_side=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server.server_address[1]


bad = 0


def expect(name, got, want):
    global bad
    ok = want in got
    bad += not ok
    print("ok  " if ok else "BAD ", name, "" if ok else f"\n     wanted: {want}\n     got:    {got}", flush=True)


def fetches(secure):
    http, https = f"http://127.0.0.1:{serve()}", f"https://localhost:{serve(secure)}"
    quiet = socket.socket()
    quiet.bind(("127.0.0.1", 0))
    closed = quiet.getsockname()[1]
    quiet.close()
    ask = lambda url, seconds="5", *body: run("fetch", "POST" if body else "GET", url, seconds, *body)
    expect("an answer with its header", ask(http + "/ok"), "status=200 why= bytes=5 type=text/plain")
    expect("404 is an answer", ask(http + "/none"), "status=404 why= bytes=12")
    expect("an empty answer", ask(http + "/empty"), "status=204 why= bytes=0")
    expect("five million bytes", ask(http + "/big"), "status=200 why= bytes=5000000 type=image/png")
    expect("a body goes along", ask(http + "/post", "5", "Hello, bone"), "status=201 why= bytes=11")
    expect("it follows to another address", ask(http + "/away"), "status=200 why= bytes=5")
    began = time.time()
    expect("a server that says nothing", ask(http + "/never", "1.5"), "status=0 why=timeout")
    expect("and that in time", "yes" if time.time() - began < 6 else "no", "yes")
    expect("an answer that breaks off", ask(http + "/break"), "status=0 why=broken")
    expect("nobody at that door", ask(f"http://127.0.0.1:{closed}/"), "status=0 why=refused")
    expect("no such server", ask("http://nosuch.invalid/"), "status=0 why=nohost")
    expect("a certificate that nobody knows", ask(https + "/ok"), "status=0 why=insecure")
    expect("no address", ask("hello"), "status=0 why=address")
    expect("a file is no address", ask("file:///C:/Windows/win.ini"), "status=0 why=address")


def lines(secure):
    port, locked = serve(None, QuietLines, Lines), serve(secure, QuietLines, Lines)
    ws, wss = f"ws://127.0.0.1:{port}", f"wss://localhost:{locked}"
    talk = lambda url, *texts, limit="100000", protocol="", trust=False: " | ".join(
        l for l in run("sock", url, protocol, limit, *texts, trust=trust).splitlines() if not l.startswith("Picked up"))
    expect("texts come back, and both say goodbye", talk(ws + "/", "hello", "two"), "text hello | text two | closed 1000")
    expect("a text of 200 and one of 20,000", talk(ws + "/", "a" * 200, "b" * 20000), "text of 200 | text of 20000 | closed 1000")
    expect("a protocol that both speak", talk(ws + "/", "hello", protocol="chat"), "text hello | closed 1000")
    expect("parts, a beat between them, a byte at a time", talk(ws + "/parts"), "text one | ping | text Grüße | closed 4001 enough")
    expect("a server that goes without a word", talk(ws + "/drop"), "broke: broken")
    expect("a server that masks", talk(ws + "/masked"), "rules 1002")
    expect("a text without an end", talk(ws + "/endless"), "rules 1009")
    expect("a text that is too long", talk(ws + "/", "a" * 2000, limit="1000"), "rules 1009")
    expect("no WebSocket there", talk(ws + "/web"), "no line: refused")
    expect("a wrong proof", talk(ws + "/proof"), "no line: refused")
    expect("nobody there", talk("ws://nosuch.invalid"), "no line: nohost")
    expect("TLS with a certificate that is trusted", talk(wss + "/", "hello", trust=True), "text hello | closed 1000")
    expect("TLS with one that is not", talk(wss + "/", "hello"), "no line: insecure")
    expect("TLS, trusted, but for another host", talk(f"wss://127.0.0.1:{locked}/", "hello", trust=True), "no line: insecure")
    expect("TLS where there is none", talk(f"wss://127.0.0.1:{port}/", "hello"), "no line: ")


def updates():
    """With real signatures of OpenSSL, on files of this computer."""
    import contextlib, io, plistlib, tempfile
    sys.path.insert(0, str(root / "tools"))
    import bone, ota

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        t = pathlib.Path(t)
        app, web = t / "app", t / "web"
        app.mkdir()
        (app / "package.blood").write_text("")
        code = [b""]

        def made(app, out, more=None):
            out.write_bytes(b"\0asm" + code[0])
            return "f1"
        ota.make_module = made

        def say(*words, keys="keys"):
            with contextlib.redirect_stdout(io.StringIO()):
                ota.main([*map(str, words), str(app), "--keys", str(t / keys)], bone.take_app)

        def info(key=""):
            (app / "Info.plist").write_bytes(plistlib.dumps({"CFBundleIdentifier": "com.me.app", "BoneUpdateKey": key}))
        info()
        say("keys")
        say("keys", keys="others")
        key, other = (ota.public_of(t / k / "private.pem") for k in ("keys", "others"))
        info(key)

        class Web(ota.Quiet):
            def __init__(self, *a, **k):
                super().__init__(*a, directory=str(web), **k)

            def log_message(self, *_):
                pass
        url = f"http://127.0.0.1:{serve(handler=Web)}"
        phone = lambda folder, running=0, at=url, key=key: " | ".join(l for l in run("update", t / folder, at, key, str(running)).splitlines() if l.startswith(("said", "runs")))

        expect("no folder there", phone("p0"), 'said "failed\\u000a0\\u000a404\\u000a" | runs 0 from the store')
        code[0] = bytes(range(256)) * 2000
        say("publish", web, "--note", "Größere Knöpfe")
        expect("an update of 512,004 bytes comes and runs", phone("p1"), 'said "ready\\u000a1\\u000a\\u000aGrößere Knöpfe" | runs 1 from a.wasm')
        expect("the same bytes are on the disk", "yes" if (t / "p1/a.wasm").read_bytes() == (web / "update-1.wasm").read_bytes() else "no", "yes")
        expect("the second start", phone("p1", at="-"), "runs 1 from a.wasm")
        expect("the third one goes back, because none began well", phone("p1", at="-"), "runs 0 from the store")
        expect("and it does not come again", phone("p1"), 'said "nothing\\u000a0\\u000abad\\u000a" | runs 0 from the store')
        expect("a phone with another key", phone("p2", key=other), 'said "failed\\u000a0\\u000asignature\\u000a" | runs 0 from the store')
        good = (web / "update.txt").read_bytes()
        (web / "update.txt").write_bytes(good.replace(b"number 1", b"number 2"))
        expect("a number that somebody changed", phone("p2"), 'said "failed\\u000a0\\u000asignature\\u000a" | runs 0 from the store')
        head, _, sign = good.rpartition(b"sign ")
        for name, one in (("no signature", b""), ("a signature without a form", base64.b64encode(b"hello")), ("half a signature", base64.b64encode(base64.b64decode(sign)[:40])),
                          ("one of zeros", base64.b64encode(bytes.fromhex("3006020100020100")))):
            (web / "update.txt").write_bytes(head + b"sign " + one + b"\n")
            expect(name, phone("p2"), 'said "failed\\u000a0\\u000asignature\\u000a" | runs 0 from the store')
        (web / "update.txt").write_bytes(b"x" * 5_000_000)
        expect("five million bytes in the place of a note", phone("p2"), 'said "failed\\u000a0\\u000alarge\\u000a" | runs 0 from the store')
        (web / "update.txt").write_bytes(good)
        module = (web / "update-1.wasm").read_bytes()
        for name, one, why in (("a module that somebody changed", module[:-1] + b"x", "sum"), ("a shorter one", module[:-1], "size"), ("a longer one", module + b"x" * 100_000, "large")):
            (web / "update-1.wasm").write_bytes(one)
            expect(name, phone("p2"), f'said "failed\\u000a0\\u000a{why}\\u000a" | runs 0 from the store')
        expect("nothing of it stays", " ".join(p.name for p in (t / "p2").iterdir() if p.suffix != ".txt") or "empty", "empty")
        (web / "update-1.wasm").write_bytes(module)
        code[0] = b"two"
        say("publish", web)
        expect("the next one", phone("p3"), "runs 2 from a.wasm")
        with open(t / "p3/a.wasm", "ab") as f:
            f.write(b"x")
        expect("a file that changed on the disk", phone("p3", at="-"), "runs 0 from the store")
        expect("may be loaded again", phone("p3"), "runs 2 from a.wasm")
        say("publish", web, "--store")
        expect("back to the store's version", phone("p3", running=2), 'said "ready\\u000a3\\u000a\\u000a" | runs 0 from the store')
        say("publish", web, "--again", "1")
        expect("and an older one again", phone("p3"), "runs 4 from a.wasm")


if __name__ == "__main__":
    build()
    secure = certificate()
    fetches(secure)
    lines(secure)
    updates()
    print(f"{bad} bad")
    sys.exit(bad > 0)
