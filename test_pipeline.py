import re
import unittest
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread
from urllib.parse import quote

from server import Reader, ThreadingHTTPServer, ROUTES

ROOT = Path(__file__).resolve().parent


class Edition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / 'index.html').read_text(encoding='utf-8')
        cls.httpd = ThreadingHTTPServer(('127.0.0.1', 0), Reader)
        cls.thread = Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.thread.join()
        cls.httpd.server_close()

    def request(self, path, method='GET'):
        conn = HTTPConnection(*self.httpd.server_address, timeout=5)
        try:
            conn.request(method, quote(path, safe='/?='))
            response = conn.getresponse()
            return response.status, response.headers, response.read()
        finally:
            conn.close()

    def test_free_access(self):
        for path in ROUTES:
            with self.subTest(path=path):
                status, headers, body = self.request(path, 'HEAD')
                self.assertEqual(status, 200)
                self.assertGreater(int(headers['Content-Length']), 0)
                self.assertEqual(body, b'')
        self.assertEqual(self.request('/view')[2].decode(), self.html)
        self.assertIn('href="./ebook_final.pdf"', self.html)
        self.assertNotRegex(self.html, r'결제|구매하기|주문하기|<script src=|fetch\(')

    def test_pdf(self):
        status, headers, data = self.request('/download')
        self.assertEqual(status, 200)
        self.assertEqual(headers['Content-Type'], 'application/pdf')
        self.assertTrue(data.startswith(b'%PDF'))
        self.assertEqual(len(re.findall(rb'/Type\s*/Page\b', data)), 120)
        for name in ('ebook_final.pdf', '꿈을_여는_공부의_새벽_완결본.pdf'):
            self.assertEqual(data, (ROOT / name).read_bytes())

    def test_reader(self):
        self.assertEqual(re.findall(r'id="p(\d+)"',self.html), [str(i) for i in range(1,121)])
        self.assertEqual(re.findall(r'data-day="(\d+)"',self.html), [str(i) for i in range(1,61)])
        self.assertEqual(self.html.count('class="prompt"'), 50)
        self.assertEqual(self.html.count('<figure>'), 92)
        ids = re.findall(r'\bid="([^"]+)"',self.html)
        self.assertEqual(len(set(ids)),len(ids))
        self.assertFalse(set(re.findall(r'href="#([^"]+)"',self.html)) - set(ids))

    def test_no_legacy_data(self):
        for file in ['ebook_system.db','mail_config.json','sales_state.json',
                     'database.py','mailer.py','dynamic_pricing.py']:
            self.assertFalse((ROOT / file).exists())
            self.assertEqual(self.request('/'+file)[0],404)
        for route in ['/api/order','/api/price','/admin','/server.py','/../server.py','/.git/config']:
            self.assertEqual(self.request(route)[0],404)
            self.assertEqual(self.request(route,'POST')[0],405)


if __name__ == '__main__':
    unittest.main()
