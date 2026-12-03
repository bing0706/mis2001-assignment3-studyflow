"""Separate local frontend server with same-origin /api proxy; development only."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith('/api/'):
            self.proxy()
        else:
            super().do_GET()

    def do_POST(self):
        self.proxy()

    do_PATCH = do_POST
    do_DELETE = do_POST

    def proxy(self):
        if not self.path.startswith('/api/'):
            self.send_error(404)
            return
        data = self.rfile.read(int(self.headers.get('Content-Length', 0))) or None
        req = Request('http://127.0.0.1:5000' + self.path, data=data,
                      headers={'Content-Type': self.headers.get('Content-Type', 'application/json')}, method=self.command)
        try:
            response = urlopen(req, timeout=10)
        except HTTPError as error:
            response = error
        except URLError:
            self.send_error(502, 'Start the backend on port 5000 first.')
            return
        with response:
            body = response.read()
            self.send_response(response.code)
            self.send_header('Content-Type', response.headers.get('Content-Type', 'application/json'))
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1] / 'frontend'
    print('StudyFlow: http://localhost:8080', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8080), partial(Handler, directory=str(root))).serve_forever()
