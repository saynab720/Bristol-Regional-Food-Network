"""HTTP client the worker uses to call the (simulated) external certification body."""
import json
import urllib.error
import urllib.request

from certification_logic import CertificationServiceUnavailable


def verify_via_http(certificate_number, base_url="http://localhost:8000", timeout=5):
    """Return the verification dict. Any outage (refused, timeout, 5xx) raises
    CertificationServiceUnavailable so the worker can throw the BPMN error."""
    req = urllib.request.Request(
        base_url.rstrip("/") + "/verify",
        data=json.dumps({"certificateNumber": certificate_number or ""}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        if exc.code >= 500:
            raise CertificationServiceUnavailable("Certification body returned %s" % exc.code)
        raise
    except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
        raise CertificationServiceUnavailable("Cannot reach certification body: %s" % exc)
