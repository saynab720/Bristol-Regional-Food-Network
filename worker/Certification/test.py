import os
import tempfile
import unittest

import db


class DbTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["FOOD_NETWORK_DB"] = os.path.join(self.tmp.name, "test.db")
        db.init_db()

    def tearDown(self):
        os.environ.pop("FOOD_NETWORK_DB", None)
        self.tmp.cleanup()

    def test_init_is_repeatable(self):
        db.init_db()
        db.init_db()

    def test_verified_certificate_marks_product_verified(self):
        db.record_certification("Honey", "ORG-123456", "VERIFIED", "Certificate is valid")
        self.assertEqual(db.get_product("Honey")["organic_verified"], 1)

    def test_not_verified_clears_flag(self):
        db.record_certification("Honey", "ORG-123456", "VERIFIED")
        db.record_certification("Honey", "ORG-123450", "NOT_VERIFIED", "expired")
        self.assertEqual(db.get_product("Honey")["organic_verified"], 0)

    def test_outage_leaves_flag_unchanged(self):
        db.record_certification("Honey", "ORG-123456", "VERIFIED")
        db.record_certification("Honey", "ORG-123459", "SERVICE_UNAVAILABLE", "timeout")
        self.assertEqual(db.get_product("Honey")["organic_verified"], 1)
        self.assertEqual(len(db.certification_history("Honey")), 2)

    def test_certificate_number_is_stored_masked(self):
        db.record_certification("Honey", "ORG-123456", "VERIFIED")
        self.assertEqual(db.certification_history("Honey")[0]["certificate_masked"], "ORG-***6")

    def test_stock_and_status(self):
        db.set_stock("Apples", 0, "2026-09-01", "2026-11-30")
        db.set_status("Apples", "OUT_OF_STOCK")
        row = db.get_product("Apples")
        self.assertEqual(row["quantity"], 0)
        self.assertEqual(row["status"], "OUT_OF_STOCK")
        self.assertEqual(row["available_to"], "2026-11-30")

    def test_negative_stock_rejected(self):
        with self.assertRaises(Exception):
            db.set_stock("Apples", -1)

    def test_unknown_status_rejected(self):
        with self.assertRaises(ValueError):
            db.set_status("Apples", "BROKEN")

    def test_sql_injection_text_is_stored_as_text(self):
        evil = "x'); DROP TABLE products;--"
        db.record_certification(evil, "ORG-123456", "VERIFIED")
        self.assertIsNotNone(db.get_product(evil))


if __name__ == "__main__":
    unittest.main()