from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
HTML_FILE = ROOT / 'Keshav.html'
DATA_FILE = ROOT / 'submissions.json'

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_html(HTML_FILE)
        elif self.path == '/health':
            self.send_json({'status': 'ok'})
        else:
            self.send_error(404, 'Not found')

    def do_POST(self):
        if self.path == '/submit':
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length).decode('utf-8')
            data = parse_qs(body)
            entry = {
                'name': data.get('name', [''])[0].strip(),
                'email': data.get('email', [''])[0].strip(),
                'service': data.get('service', [''])[0].strip(),
                'message': data.get('message', [''])[0].strip(),
            }

            submissions = []
            if DATA_FILE.exists():
                submissions = json.loads(DATA_FILE.read_text(encoding='utf-8'))
            submissions.append(entry)
            DATA_FILE.write_text(json.dumps(submissions, indent=2), encoding='utf-8')

            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(b'<!DOCTYPE html><html><body><h2>Thank you!</h2><p>Your request has been received.</p><p><a href=\'/\'>Go back</a></p></body></html>')
        else:
            self.send_error(404, 'Not found')

    def send_html(self, path):
        content = path.read_text(encoding='utf-8')
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(content.encode('utf-8'))

    def send_json(self, payload):
        body = json.dumps(payload).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(body)

if __name__ == '__main__':
    server = HTTPServer(('0.0.0.0', 8000), Handler)
    print('Server running at http://localhost:8000')
    server.serve_forever()
