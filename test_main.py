import os
import unittest
from http.client import HTTPConnection
from http.server import HTTPServer
from io import BytesIO
from threading import Thread
from unittest.mock import patch
from urllib.error import URLError

from main import HelloHandler


class HolaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), HelloHandler)
        thread = Thread(target=cls.server.serve_forever)
        thread.start()
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(thread.join)
        cls.addClassCleanup(cls.server.shutdown)

    def get(self, path):
        connection = HTTPConnection(*self.server.server_address, timeout=5)
        self.addCleanup(connection.close)
        connection.request("GET", path)
        response = connection.getresponse()
        return response.status, response.read()

    @patch.dict(os.environ, {"CHAO_URL": "http://backend.test:8000/"})
    @patch("main.urlopen")
    def test_hola_forwards_chao_response(self, fetch):
        for body in (b"chao", b"otra respuesta"):
            with self.subTest(body=body):
                fetch.return_value = BytesIO(body)
                self.assertEqual(self.get("/hola"), (200, body))
                fetch.assert_called_once_with("http://backend.test:8000/chao", timeout=3)
                fetch.reset_mock()

    @patch.dict(os.environ, {"CHAO_URL": "http://backend.test:8000"})
    @patch("main.urlopen", side_effect=URLError("connection refused"))
    def test_hola_when_chao_is_unavailable(self, fetch):
        self.assertEqual(self.get("/hola")[0], 502)

    @patch.dict(os.environ, {"CHAO_URL": ""})
    def test_hola_without_chao_url(self):
        self.assertEqual(self.get("/hola")[0], 503)

    @patch("main.urlopen")
    def test_live_is_independent_of_chao(self, fetch):
        self.assertEqual(self.get("/live"), (200, b"ok"))
        fetch.assert_not_called()
