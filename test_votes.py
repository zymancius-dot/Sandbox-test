import json
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from server import make_server


class Poll(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.database = folder.name + "/test.sqlite3"
        self.start()

    def start(self):
        self.server = make_server(("127.0.0.1", 0), self.database)
        self.url = "http://127.0.0.1:%d/votes" % self.server.server_port
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def vote(self, n, film="kopa"):
        body = json.dumps({"id": "%032x" % n, "film": film}).encode()
        with urlopen(Request(self.url, body, {"Content-Type": "application/json"})) as r:
            return json.load(r)

    def test_parallel_and_restart(self):
        with ThreadPoolExecutor(5) as pool:
            list(pool.map(self.vote, range(20)))
        self.tearDown()
        self.start()
        with urlopen(self.url) as response:
            self.assertEqual(json.load(response), {"kopa": 20, "namuose": 0})

    def test_retry(self):
        self.vote(1)
        self.assertEqual(self.vote(1)["kopa"], 1)
        with self.assertRaises(HTTPError) as error:
            self.vote(1, "namuose")
        self.assertEqual(error.exception.code, 409)

    def test_bad_film(self):
        with self.assertRaises(HTTPError) as error:
            self.vote(1, "other")
        self.assertEqual(error.exception.code, 400)
