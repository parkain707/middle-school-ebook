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
        self.assertEqual(len(re.findall(rb'/Type\s*/Page\b', data)), 126)
        for name in ('ebook_final.pdf', '꿈을_여는_공부의_새벽_완결본.pdf'):
            self.assertEqual(data, (ROOT / name).read_bytes())

    def test_reader(self):
        self.assertEqual(re.findall(r'id="p(\d+)"',self.html), [str(i) for i in range(1,127)])
        self.assertEqual(re.findall(r'data-day="(\d+)"',self.html), [str(i) for i in range(1,61)])
        self.assertEqual(self.html.count('class="prompt"'), 45)
        self.assertEqual(self.html.count('<figure>'), 84)
        ids = re.findall(r'\bid="([^"]+)"',self.html)
        self.assertEqual(len(set(ids)),len(ids))
        self.assertFalse(set(re.findall(r'href="#([^"]+)"',self.html)) - set(ids))

    def test_student_prompts(self):
        self.assertNotRegex(self.html, '학부모|부모님|보호자와 함께|부모 가이드|가족 학습|120쪽')
        self.assertIn('max="126"', self.html)
        self.assertIn('무분별한 사용', self.html)
        names = '국어 수학 영어 과학 사회 역사 도덕 기술·가정 정보 음악 미술 체육 한문 진로와_직업'.split()
        for n, name in enumerate(names, 103):
            subject = name.replace('_', ' ')
            self.assertIn(f'href="#p{n}">{subject} ', self.html)
            chapter = self.html.split(f'id="p{n}"', 1)[1].split('</article>', 1)[0]
            self.assertIn(f'<h2>{subject}　/　AI와 연습하기', chapter)
            self.assertEqual(chapter.count('class="practice"'), 5)
            self.assertEqual(chapter.count('이어서 묻기</h3>'), 1)
            self.assertEqual(chapter.count('혼자 확인'), 1)
            self.assertEqual(len(re.findall(r'<p>[^<]*?\[[^<]+?\][^<]*?</p>', chapter)), 4)
        prompts = re.findall(r'class="practice"><h3>.+?</h3><p>(.+?)</p>', self.html)
        self.assertEqual(len(set(prompts)), 70)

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
