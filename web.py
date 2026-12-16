import os
import signal
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/health"):
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"ok")
        else:
            self.send_error(404)

    def do_HEAD(self):
        if self.path in ("/", "/health"):
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
        else:
            self.send_error(404)

    def log_message(self, format, *args):
        pass


port = int(os.environ.get("PORT", "10000"))
server = ThreadingHTTPServer(("0.0.0.0", port), HealthHandler)

server_thread = threading.Thread(
    target=server.serve_forever,
    daemon=True
)
server_thread.start()

bot = subprocess.Popen([sys.executable, "main.py"])


def shutdown(signum, frame):
    if bot.poll() is None:
        bot.terminate()
    server.shutdown()


signal.signal(signal.SIGTERM, shutdown)
signal.signal(signal.SIGINT, shutdown)

print(f"Servidor web iniciado na porta {port}", flush=True)

try:
    return_code = bot.wait()
    print(f"Bot encerrado com código {return_code}", flush=True)
finally:
    server.shutdown()
    server.server_close()
    if bot.poll() is None:
        bot.terminate()
        bot.wait()
