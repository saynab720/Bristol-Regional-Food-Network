import threading
import unittest

from certification_client import verify_via_http
from certification_logic import CertificationServiceUnavailable
from mock_certification_body import make_server

PORT = 8765
URL = "http://localhost:%d" % PORT


class HttpIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(PORT)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_verified_over_http(self):
        self.assertEqual(verify_via_http("ORG-123456", URL)["verificationStatus"], "VERIFIED")

    def test_expired_over_http(self):
        r = verify_via_http("ORG-123450", URL)
        self.assertEqual(r["verificationStatus"], "NOT_VERIFIED")
        self.assertIn("expired", r["verificationReason"])

    def test_503_becomes_unavailable(self):
        with self.assertRaises(CertificationServiceUnavailable):
            verify_via_http("ORG-123459", URL)

    def test_stopped_service_becomes_unavailable(self):
        with self.assertRaises(CertificationServiceUnavailable):
            verify_via_http("ORG-123456", "http://localhost:8799", timeout=1)


if __name__ == "__main__":
    unittest.main()
