"""Runs the certification test scenarios through the worker's own handler and the SQLite database.

No Camunda engine or BPMN is needed: this proves the worker logic, the mock certification
service and the audit trail. It prints which BPMN route each result would trigger
(verified / additional evidence / manual review) so the table can go in docs/Test_Evidence.md.

Usage (mock service running in another terminal):   python run_scenarios.py
Without the mock service (rules run in-process):    set CERT_BODY_MODE=local   then   python run_scenarios.py
Uses its own database file (scenario_test.db), deleted at the start of each run.
"""
import logging
import os

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["FOOD_NETWORK_DB"] = os.path.join(HERE, "scenario_test.db")
if os.path.exists(os.environ["FOOD_NETWORK_DB"]):
    os.remove(os.environ["FOOD_NETWORK_DB"])

import db  # noqa: E402  (after the env var so the test DB is used)
from certification_logic import CertificationServiceUnavailable  # noqa: E402
from verification_handler import handle_verification  # noqa: E402

logging.disable(logging.CRITICAL)  # keep the table readable

# (test id, description, product, certificate number, expected status, BPMN route that follows)
SCENARIOS = [
    ("T02", "Valid certificate",             "Organic Carrots", "ORG-123456", "VERIFIED",            "Listing continues (Verified flow)"),
    ("T03", "Expired certificate",           "Organic Apples",  "ORG-123450", "NOT_VERIFIED",        "Provide additional evidence -> manual review"),
    ("T04", "Invalid format",                "Organic Kale",    "ABC-1",      "NOT_VERIFIED",        "Provide additional evidence -> manual review"),
    ("T05", "Service unavailable (ORG-...9)","Organic Honey",   "ORG-123459", "SERVICE_UNAVAILABLE", "Error boundary CERT_SERVICE_UNAVAILABLE -> manual review"),
    ("T06", "Empty certificate number",      "Organic Eggs",    "",           "NOT_VERIFIED",        "Provide additional evidence -> manual review"),
]


def run():
    db.init_db()
    rows = []
    for tid, desc, product, cert, expected, route in SCENARIOS:
        try:
            status = handle_verification(cert, product)["verificationStatus"]
        except CertificationServiceUnavailable:
            status = "SERVICE_UNAVAILABLE"
        rows.append((tid, desc, cert or "(empty)", expected, status, "PASS" if status == expected else "FAIL", route))

    mode = "HTTP mock service" if os.getenv("CERT_BODY_MODE", "http").lower() == "http" else "in-process rules"
    print(f"\nCertification scenarios  (checked via: {mode})\n")
    print(f"{'ID':<4} {'Scenario':<31} {'Certificate':<12} {'Expected':<20} {'Actual':<20} Result")
    print("-" * 100)
    for tid, desc, cert, expected, actual, result, _ in rows:
        print(f"{tid:<4} {desc:<31} {cert:<12} {expected:<20} {actual:<20} {result}")
    print("\nBPMN route each result would trigger:")
    for r in rows:
        print(f"  {r[0]}: {r[6]}")

    print("\nAudit trail in SQLite (certification_checks):")
    with db.connect() as conn:
        for r in conn.execute(
            "SELECT p.product_name, c.certificate_masked, c.status, c.reason "
            "FROM certification_checks c JOIN products p ON p.id = c.product_id ORDER BY c.id"
        ):
            print(f"  {r[0]:<16} {r[1]:<12} {r[2]:<20} {r[3]}")
    print("\nProducts table (organic_verified flag):")
    with db.connect() as conn:
        for r in conn.execute("SELECT product_name, organic_verified, status FROM products ORDER BY id"):
            print(f"  {r[0]:<16} organic_verified={r[1]}  status={r[2]}")
    print(f"\nPassed {sum(r[5] == 'PASS' for r in rows)} of {len(rows)}")
    return all(r[5] == "PASS" for r in rows)


if __name__ == "__main__":
    raise SystemExit(0 if run() else 1)