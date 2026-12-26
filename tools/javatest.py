"""Tries Android's side of the internet on a Windows PC with a Java of its own (a JDK, 64 bits):

    python tools/javatest.py PATH/TO/bin/server/jvm.dll

It starts servers that answer well, badly, slowly or not at all, and lets bench/java ask them. Nothing of it gets into an app."""
import pathlib, shutil, socket, ssl, subprocess, sys, threading, time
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


def run(*args, wait=60):
    try:
        r = subprocess.run([str(exe), JVM, *args], capture_output=True, timeout=wait, stdin=subprocess.DEVNULL)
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
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(out / "cert.pem", out / "key.pem")
    return context


class Quiet(ThreadingHTTPServer):
    def handle_error(self, *_):
        """Clients that go away in the middle are part of the test."""


def serve(secure=None):
    server = Quiet(("127.0.0.1", 0), Server)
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


if __name__ == "__main__":
    build()
    fetches(certificate())
    print(f"{bad} bad")
    sys.exit(bad > 0)
