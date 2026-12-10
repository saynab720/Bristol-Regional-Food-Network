"""Camunda 8 job worker for the service task 'Verify organic certification'.

Job type (set on the service task in the BPMN):  verify-organic-certification

Input variables : certificateNumber (string), productName (string, optional)
Output variables: verificationStatus ("VERIFIED" | "NOT_VERIFIED"), verificationReason
BPMN error      : CERT_SERVICE_UNAVAILABLE  -> caught by an error boundary event
Other exception : job fails, retries decrease, incident at 0 retries (technical failure)

"""
import asyncio
import logging
import os

from pyzeebe import ZeebeWorker, create_camunda_cloud_channel, create_insecure_channel
from pyzeebe.errors import BusinessError

import db
from certification_logic import ERROR_SERVICE_UNAVAILABLE, CertificationServiceUnavailable
from verification_handler import handle_verification

# By default the worker calls the separate mock service over HTTP (CERT_BODY_URL).
# Set CERT_BODY_MODE=local to use the rules in-process instead (quick test, no second terminal).
# The checking, database write and logging live in verification_handler.py.

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("cert-worker")


def build_channel():
    """SaaS cluster if ZEEBE_CLUSTER_ID is set, otherwise a local cluster (ZEEBE_ADDRESS, default localhost:26500)."""
    cluster_id = os.getenv("ZEEBE_CLUSTER_ID")
    if cluster_id:
        return create_camunda_cloud_channel(
            client_id=os.environ["ZEEBE_CLIENT_ID"],
            client_secret=os.environ["ZEEBE_CLIENT_SECRET"],
            cluster_id=cluster_id,
            region=os.getenv("ZEEBE_REGION", "bru-2"),
        )
    return create_insecure_channel(grpc_address=os.getenv("ZEEBE_ADDRESS", "localhost:26500"))


async def main():
    db.init_db()
    worker = ZeebeWorker(build_channel())

    @worker.task(task_type="verify-organic-certification")
    async def verify_organic_certification(certificateNumber: str = "", productName: str = ""):
        try:
            return handle_verification(certificateNumber, productName)  # returned dict becomes process variables
        except CertificationServiceUnavailable:
            # Becomes a BPMN error that the boundary event on the service task catches.
            raise BusinessError(ERROR_SERVICE_UNAVAILABLE)

    log.info("Worker started, waiting for 'verify-organic-certification' jobs")
    await worker.work()


if __name__ == "__main__":
    asyncio.run(main())