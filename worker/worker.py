
import asyncio
import logging
import os
from datetime import date, datetime

from pyzeebe import ZeebeWorker, create_camunda_cloud_channel


# ==================================================
# 1. CAMUNDA CLOUD CONFIGURATION
# ==================================================

CAMUNDA_CLUSTER_ID = "848240b1-573c-4a07-bd52-723bea5b23b7"
CAMUNDA_CLUSTER_REGION = "lhr-1"

CAMUNDA_CLIENT_ID = os.getenv("CAMUNDA_CLIENT_ID")
CAMUNDA_CLIENT_SECRET = os.getenv("CAMUNDA_CLIENT_SECRET")


# ==================================================
# 2. LOGGING CONFIGURATION
# ==================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# ==================================================
# 3. HELPER FUNCTIONS
# ==================================================

def parse_date(value):
    """Convert date or date-time strings into date objects."""

    if not isinstance(value, str) or not value.strip():
        raise ValueError("A valid date is required")

    value = value.strip()

    try:
        if "T" in value:
            return datetime.fromisoformat(
                value.replace("Z", "+00:00")
            ).date()

        return date.fromisoformat(value)

    except ValueError:
        raise ValueError(
            f"Invalid date format: {value}. "
            "Use YYYY-MM-DD or an ISO date-time."
        )


def validate_product_data(
    product_id,
    stock_quantity,
    availability_start_date,
    availability_end_date
):
    """Validate product stock and seasonal availability information."""

    if not isinstance(product_id, str) or not product_id.strip():
        raise ValueError("Product ID is required")

    if (
        isinstance(stock_quantity, bool)
        or not isinstance(stock_quantity, int)
        or stock_quantity < 0
    ):
        raise ValueError(
            "Stock quantity must be a non-negative integer"
        )

    start_date = parse_date(availability_start_date)
    end_date = parse_date(availability_end_date)

    if end_date < start_date:
        raise ValueError(
            "Availability end date cannot be before start date"
        )

    return start_date, end_date


# ==================================================
# 4. MAIN WORKER
# ==================================================

async def main():

    # Check Camunda credentials

    if not CAMUNDA_CLIENT_ID:
        raise ValueError(
            "CAMUNDA_CLIENT_ID environment variable is missing"
        )

    if not CAMUNDA_CLIENT_SECRET:
        raise ValueError(
            "CAMUNDA_CLIENT_SECRET environment variable is missing"
        )

    logger.info("Connecting to Camunda Cloud...")
    logger.info("Cluster ID: %s", CAMUNDA_CLUSTER_ID)
    logger.info("Cluster region: %s", CAMUNDA_CLUSTER_REGION)

    # Connect to Camunda Cloud

    channel = create_camunda_cloud_channel(
        client_id=CAMUNDA_CLIENT_ID,
        client_secret=CAMUNDA_CLIENT_SECRET,
        cluster_id=CAMUNDA_CLUSTER_ID,
        region=CAMUNDA_CLUSTER_REGION
    )

    worker = ZeebeWorker(channel)

    # --------------------------------------------------
    # HANDLER 1: Validate product availability
    # --------------------------------------------------

    @worker.task(task_type="validate-product-availability")
    async def validate_product_availability(
        productId: str,
        stockQuantity: int,
        availabilityStartDate: str,
        availabilityEndDate: str
    ):

        logger.info("Validating product %s", productId)

        start_date, end_date = validate_product_data(
            productId,
            stockQuantity,
            availabilityStartDate,
            availabilityEndDate
        )

        logger.info(
            "Product %s passed validation",
            productId
        )

        return {
            "productId": productId,
            "stockQuantity": stockQuantity,
            "availabilityStartDate": start_date.isoformat(),
            "availabilityEndDate": end_date.isoformat(),
            "validationSuccessful": True
        }

    # --------------------------------------------------
    # HANDLER 2: Check stock quantity
    # --------------------------------------------------

    @worker.task(task_type="check-stock-quantity")
    async def check_stock_quantity(
        stockQuantity: int
    ):

        logger.info(
            "Checking stock quantity: %s",
            stockQuantity
        )

        has_stock = stockQuantity > 0

        logger.info(
            "Stock available: %s",
            has_stock
        )

        return {
            "stockQuantity": stockQuantity,
            "hasStock": has_stock
        }

    # --------------------------------------------------
    # HANDLER 3: Mark product as available
    # --------------------------------------------------

    @worker.task(task_type="mark-product-available")
    async def mark_product_available(
        productId: str
    ):

        logger.info(
            "Product %s is available",
            productId
        )

        return {
            "productStatus": "available",
            "isAvailable": True
        }

    # --------------------------------------------------
    # HANDLER 4: Mark product as out of stock
    # --------------------------------------------------

    @worker.task(task_type="mark-product-out-of-stock")
    async def mark_product_out_of_stock(
        productId: str
    ):

        logger.info(
            "Product %s is out of stock",
            productId
        )

        return {
            "productStatus": "out_of_stock",
            "isAvailable": False
        }

    # --------------------------------------------------
    # HANDLER 5: Mark product as out of season
    # --------------------------------------------------

    @worker.task(task_type="mark-product-out-of-season")
    async def mark_product_out_of_season(
        productId: str
    ):

        logger.info(
            "Product %s is out of season",
            productId
        )

        return {
            "productStatus": "out_of_season",
            "isAvailable": False
        }

    # --------------------------------------------------
    # HANDLER 6: Notify producer of availability
    # --------------------------------------------------

    @worker.task(task_type="notify-producer-availability")
    async def notify_producer_availability(
        productId: str,
        productStatus: str
    ):

        message = (
            f"Product {productId} availability updated: "
            f"{productStatus}"
        )

        # Simulated producer notification

        logger.info(
            "PRODUCER NOTIFICATION: %s",
            message
        )

        return {
            "notificationSent": True,
            "notificationMessage": message
        }

    # --------------------------------------------------
    # HANDLER 7: Publish producer availability update
    # --------------------------------------------------

    @worker.task(
        task_type="publish-producer-availability-update"
    )
    async def publish_producer_availability_update():

        logger.info(
            "Publishing producer availability update"
        )

        # Simulated publishing operation

        logger.info(
            "Producer availability update published successfully"
        )

        return {
            "notificationSent": True,
            "availabilityUpdatePublished": True
        }

    # ==================================================
    # 5. START WORKER
    # ==================================================

    logger.info(
        "All seven service-task handlers registered successfully."
    )

    logger.info(
        "Worker started. Waiting for Camunda Cloud jobs..."
    )

    try:
        await worker.work()

    finally:
        await channel.close()
        logger.info("Camunda Cloud connection closed")


# ==================================================
# 6. START APPLICATION
# ==================================================

if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        logger.info("Worker stopped by user")

    except Exception:
        logger.exception(
            "Worker stopped because of an error"
        )
