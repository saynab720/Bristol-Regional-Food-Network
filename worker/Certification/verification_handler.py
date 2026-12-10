"""The business logic of the 'verify-organic-certification' job, kept separate from Camunda.

worker.py calls handle_verification() for every job; run_scenarios.py calls the same function
directly, so the six test scenarios exercise exactly the code the worker runs (no BPMN needed).

"""
import logging
import os

import db
from certification_client import verify_via_http
from certification_logic import CertificationServiceUnavailable, mask, verify_certificate

log = logging.getLogger("cert-worker")


def _use_http():
    return os.getenv("CERT_BODY_MODE", "http").lower() == "http"


def _body_url():
    return os.getenv("CERT_BODY_URL", "http://localhost:8000")


def save_check(product_name, certificate_number, status, reason):
    """Write the audit row. A database problem is logged but must not stop the producer's listing."""
    try:
        db.record_certification(product_name, certificate_number, status, reason)
    except Exception:
        log.exception("Could not save the certification check to the database")


def handle_verification(certificate_number, product_name):
    """Return {"verificationStatus", "verificationReason"}; raise CertificationServiceUnavailable on an outage."""
    log.info("Verifying certificate %s for product '%s'", mask(certificate_number), product_name)
    try:
        if _use_http():
            result = verify_via_http(certificate_number, _body_url())
        else:
            result = verify_certificate(certificate_number)
    except CertificationServiceUnavailable as exc:
        log.warning("Certification service unavailable: %s", exc)
        save_check(product_name, certificate_number, "SERVICE_UNAVAILABLE", str(exc))
        raise
    log.info("Result: %s", result["verificationStatus"])
    save_check(product_name, certificate_number, result["verificationStatus"], result["verificationReason"])
    return result