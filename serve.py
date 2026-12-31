"""Local preview with single byte range requests for video chapter seeking."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re

class Preview(SimpleHTTPRequestHandler):
    def send_head(self):
        self.remaining = None
        file = Path(self.translate_path(self.path))
        if not (file.is_file() and file.suffix == '.mp4'):
            return super().send_head()
        size = file.stat().st_size
        match = re.fullmatch(r'bytes=(\d+)-(\d*)', self.headers.get('Range', ''))
        first, last = 0, size - 1
        if match:
            first = int(match[1])
            last = min(last, int(match[2] or last))
            if first > last:
                self.send_response(416)
                self.send_header('Content-Range', f'bytes */{size}')
                self.end_headers()
                return None
        data = file.open('rb')
        data.seek(first)
        self.remaining = last - first + 1
        self.send_response(206 if match else 200)
        if match:
            self.send_header('Content-Range', f'bytes {first}-{last}/{size}')
        self.send_header('Content-Type', 'video/mp4')
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Length', str(self.remaining))
        self.end_headers()
        return data

    def copyfile(self, source, target):
        try:
            if self.remaining is None:
                return super().copyfile(source, target)
            while self.remaining:
                chunk = source.read(min(self.remaining, 65536))
                if not chunk:
                    break
                target.write(chunk)
                self.remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass

if __name__ == '__main__':
    from functools import partial
    handler = partial(Preview, directory=str(Path(__file__).resolve().parent / 'docs'))
    print('http://127.0.0.1:8035/')
    ThreadingHTTPServer(('127.0.0.1', 8035), handler).serve_forever()
