"""Read-only HTTP compatibility routes for the free edition."""
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import copyfileobj
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
PDF = 'ebook_final.pdf'
STATIC = {
    'index.html': 'text/html; charset=utf-8',
    'ebook_final_reader.html': 'text/html; charset=utf-8',
    'ebook_60p_expanded.html': 'text/html; charset=utf-8',
    'landing_page.html': 'text/html; charset=utf-8',
    'embed_widget.html': 'text/html; charset=utf-8',
    'cover.jpg': 'image/jpeg',
    PDF: 'application/pdf',
}
ROUTES = {'/'+name: name for name in STATIC}
ROUTES.update({'/': 'index.html', '/view': 'index.html', '/widget': 'embed_widget.html',
               '/download': PDF, '/꿈을_여는_공부의_새벽_완결본.pdf': PDF})


class Reader(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            route = unquote(urlsplit(self.path).path)
        except ValueError:
            return self.send_error(400)
        name = ROUTES.get(route)
        if not name:
            return self.send_error(404)
        try:
            file = (ROOT / name).open('rb')
        except OSError:
            return self.send_error(404)
        with file:
            self.send_response(200)
            self.send_header('Content-Type', STATIC[name])
            self.send_header('Content-Length', str(os.fstat(file.fileno()).st_size))
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Referrer-Policy', 'no-referrer')
            if route == '/download':
                self.send_header('Content-Disposition', 'attachment; filename="ebook_final.pdf"')
            self.end_headers()
            if self.command == 'GET':
                copyfileobj(file, self.wfile)

    do_HEAD = do_GET

    def do_POST(self):
        self.send_response(405)
        self.send_header('Allow', 'GET, HEAD')
        self.end_headers()

    def log_message(self, *args):
        pass  # Do not log old links containing personal query parameters.


if __name__ == '__main__':
    with ThreadingHTTPServer(('', int(os.getenv('PORT', '5000'))), Reader) as server:
        server.serve_forever()
