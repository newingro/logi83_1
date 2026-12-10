"""Static server that behaves like Vercel with cleanUrls: /a/b -> a/b.html or a/b/index.html, 404.html otherwise."""
import http.server, os, sys, urllib.parse
ROOT = sys.argv[1]; PORT = int(sys.argv[2])
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
    def send_head(s):
        p = urllib.parse.urlsplit(s.path).path
        fs = os.path.join(ROOT, p.lstrip('/'))
        if os.path.isdir(fs) and os.path.exists(os.path.join(fs, 'index.html')):
            s.path = p.rstrip('/') + '/index.html'
        elif not os.path.exists(fs) and os.path.exists(fs.rstrip('/') + '.html'):
            s.path = p.rstrip('/') + '.html'
        elif not os.path.exists(fs):
            s.send_response(404); s.send_header('Content-Type', 'text/html; charset=utf-8'); b = open(os.path.join(ROOT, '404.html'), 'rb').read()
            s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b); return None
        return super().send_head()
http.server.ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
