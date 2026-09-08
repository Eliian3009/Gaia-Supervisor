"""mobile/server.py — Serveur HTTP simple pour l'interface mobile Gaia-Opal.

Usage : python mobile/server.py [port]
Défaut : 8080

Accès :
  - Local : http://localhost:8080
  - iPhone : http://<IP_PC>:8080
"""
import http.server
import socketserver
import os
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
MOBILE_DIR = os.path.dirname(os.path.abspath(__file__))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=MOBILE_DIR, **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        super().end_headers()

    def log_message(self, format, *args):
        print(f"[Mobile] {self.address_string()} - {format % args}")


def main():
    with socketserver.TCPServer(("0.0.0.0", PORT), Handler) as httpd:
        print(f"=" * 50)
        print(f"  🔥 Gaia-Opal Mobile Server")
        print(f"=" * 50)
        print(f"  Port : {PORT}")
        print(f"  Local : http://localhost:{PORT}")
        print(f"  Réseau : http://0.0.0.0:{PORT}")
        print(f"=" * 50)
        print(f"  Ctrl+C pour arrêter")
        print(f"=" * 50)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[Mobile] Arrêt du serveur")
            httpd.shutdown()


if __name__ == "__main__":
    main()
