import os
import unittest

from certification_logic import (
    NOT_VERIFIED, VERIFIED, CertificationServiceUnavailable, mask, verify_certificate,
)


class VerifyCertificateTests(unittest.TestCase):
    def setUp(self):
        os.environ.pop("SIMULATE_OUTAGE", None)

    def test_valid_certificate_is_verified(self):
        self.assertEqual(verify_certificate("ORG-123456")["verificationStatus"], VERIFIED)

    def test_lowercase_and_spaces_are_normalised(self):
        self.assertEqual(verify_certificate("  org-123456 ")["verificationStatus"], VERIFIED)

    def test_expired_certificate_is_not_verified(self):
        r = verify_certificate("ORG-123450")
        self.assertEqual(r["verificationStatus"], NOT_VERIFIED)
        self.assertIn("expired", r["verificationReason"])

    def test_bad_format_is_not_verified(self):
        for bad in ["", None, "12345", "ORG-12", "ABC-123456", "ORG-1234567"]:
            self.assertEqual(verify_certificate(bad)["verificationStatus"], NOT_VERIFIED, bad)

    def test_ending_in_nine_means_service_unavailable(self):
        with self.assertRaises(CertificationServiceUnavailable):
            verify_certificate("ORG-123459")

    def test_outage_switch_forces_unavailable(self):
        os.environ["SIMULATE_OUTAGE"] = "true"
        with self.assertRaises(CertificationServiceUnavailable):
            verify_certificate("ORG-123456")

    def test_mask_hides_middle_of_certificate_number(self):
        self.assertEqual(mask("ORG-123456"), "ORG-***6")
        self.assertEqual(mask(""), "<empty>")


if __name__ == "__main__":
    unittest.main()
