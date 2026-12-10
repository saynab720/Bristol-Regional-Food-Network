"""Simulated Organic Certification Body (UC1-01).

Pure Python, no Camunda dependency, so it can be unit tested on its own.
There is NO real certification-body API behind this. The rules below exist so
that every outcome and exception path in the BPMN can be demonstrated on demand.

Test rules, driven by the certificate number entered on the form:
  ORG-<6 digits>, last digit 1-8 -> VERIFIED
  ORG-<6 digits>, last digit 0   -> NOT_VERIFIED (certificate expired)
  ORG-<6 digits>, last digit 9   -> service unavailable (BPMN error)
  anything else                  -> NOT_VERIFIED (invalid format)
"""
import os
import re

CERT_PATTERN = re.compile(r"^ORG-\d{6}$")

VERIFIED = "VERIFIED"
NOT_VERIFIED = "NOT_VERIFIED"

ERROR_SERVICE_UNAVAILABLE = "CERT_SERVICE_UNAVAILABLE"


class CertificationServiceUnavailable(Exception):
    """Raised when the (simulated) certification body cannot be reached."""


def mask(certificate_number: str) -> str:
    """Keep personal/business identifiers out of logs (data minimisation)."""
    if not certificate_number:
        return "<empty>"
    return certificate_number[:4] + "***" + certificate_number[-1:]


def verify_certificate(certificate_number: str) -> dict:
    """Return the verification result, or raise CertificationServiceUnavailable."""
    if os.getenv("SIMULATE_OUTAGE", "").lower() == "true":
        raise CertificationServiceUnavailable("Simulated outage switched on")

    cert = (certificate_number or "").strip().upper()

    if not CERT_PATTERN.match(cert):
        return {
            "verificationStatus": NOT_VERIFIED,
            "verificationReason": "Certificate number format is invalid (expected ORG-123456)",
        }

    last_digit = cert[-1]
    if last_digit == "9":
        raise CertificationServiceUnavailable("Simulated certification body timeout")
    if last_digit == "0":
        return {
            "verificationStatus": NOT_VERIFIED,
            "verificationReason": "Certificate has expired",
        }
    return {
        "verificationStatus": VERIFIED,
        "verificationReason": "Certificate is valid",
    }
