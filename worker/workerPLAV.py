"""UC1-01: Product Listing and Verification — local Camunda test worker."""
import asyncio
import logging
import math
import os
import uuid
from datetime import date, datetime
from pyzeebe import ZeebeWorker, create_insecure_channel

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
CATEGORIES = {'Vegetables', 'Dairy', 'Bakery', 'Preserves', 'Seasonal specialities'}
ALLERGENS = {'Celery', 'Cereals containing gluten', 'Crustaceans', 'Eggs', 'Fish', 'Lupin', 'Milk', 'Molluscs', 'Mustard', 'Peanuts', 'Sesame', 'Soybeans', 'Sulphur dioxide and sulphites', 'Tree nuts', 'None'}


def parse_date(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Date is required')
    return datetime.fromisoformat(value.replace('Z', '+00:00')).date() if 'T' in value else date.fromisoformat(value)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


async def main():
    address = os.getenv('ZEEBE_ADDRESS', 'localhost:26500')
    channel = create_insecure_channel(grpc_address=address)
    worker = ZeebeWorker(channel)

    @worker.task(task_type="receive-product-listing")
    async def receive_product_listing(productName):

        logger.info(
            "Product listing received: %s",
            productName
        )

        return {
            "listingReceived": True
        }

    @worker.task(task_type='validate-product-details')
    async def validate_product_details(productName=None, description=None,
                                       category=None, price=None, stockQuantity=None,
                                       availableFrom=None, availableTo=None,
                                       farmOrigin=None, harvestDate=None, bestBefore=None,
                                       allergens=None, organicClaimed=False,
                                       certificateNumber=None):
        errors = []
        for label, value in [('Product name', productName), ('Description', description), ('Farm origin', farmOrigin)]:
            if not nonempty(value):
                errors.append(f'{label} is required')
        if not isinstance(category, str) or category not in CATEGORIES:
            errors.append('Invalid product category')
        if isinstance(price, bool) or not isinstance(price, (int, float)) or not math.isfinite(price) or price <= 0:
            errors.append('Price must be a positive number')
        if isinstance(stockQuantity, bool) or not isinstance(stockQuantity, int) or stockQuantity < 0:
            errors.append('Stock quantity must be a non-negative integer')
        try:
            if parse_date(availableTo) < parse_date(availableFrom):
                errors.append('Availability end date precedes start date')
        except ValueError:
            errors.append('Valid availability dates are required')
        harvest = best = None
        if harvestDate not in (None, ''):
            try:
                harvest = parse_date(harvestDate)
                if harvest > date.today():
                    errors.append('Harvest date cannot be in the future')
            except ValueError:
                errors.append('Invalid harvest date')
        if bestBefore not in (None, ''):
            try:
                best = parse_date(bestBefore)
            except ValueError:
                errors.append('Invalid best-before date')
        if harvest and best and best < harvest:
            errors.append('Best-before date precedes harvest date')
        if not isinstance(allergens, list) or not allergens or any(not isinstance(a, str) or a not in ALLERGENS for a in allergens):
            errors.append('Select valid allergens or None')
        elif 'None' in allergens and len(allergens) > 1:
            errors.append('None cannot be combined with other allergens')
        if not isinstance(organicClaimed, bool):
            errors.append('Organic claim must be a Boolean')
        elif organicClaimed and not nonempty(certificateNumber):
            errors.append('Certificate number is required for organic products')
        logger.info('Validation for %s: %s', productName, errors or 'Passed')
        return {'detailsValid': not errors, 'validationErrors': '; '.join(errors),
                'certificateVerified': False, 'verificationResult': None}

    @worker.task(task_type='check-organic-certificate')
    async def check_organic_certificate(certificateNumber=None):
        # Simulated external service; these are fictional test certificates.
        result = {'ORG-12345': 'verified', 'ORG-00000': 'unavailable'}.get(certificateNumber, 'not_verified')
        logger.info('Certification result: %s', result)
        return {'verificationResult': result, 'certificateVerified': result == 'verified'}

    @worker.task(task_type='publish-product')
    async def publish_product(productName=None, detailsValid=False, organicClaimed=False,
                              certificateVerified=False, productId=None):
        if detailsValid is not True or not isinstance(organicClaimed, bool) or (organicClaimed and certificateVerified is not True):
            raise ValueError('Publication blocked: listing has not been approved')
        # Simulated publication; no database is connected.
        product_id = productId or str(uuid.uuid4())
        logger.info('SIMULATED PUBLICATION: %s | ID: %s', productName, product_id)
        return {'productId': product_id}

    @worker.task(task_type='notify-producer')
    async def notify_producer(productName=None, productId=None, detailsValid=False,
                              validationErrors=None, verificationResult=None,
                              certificateVerified=False):
        if productId:
            message = f'{productName} published successfully. ID: {productId}'
        elif detailsValid is not True:
            message = f'Please correct {productName}: {validationErrors}'
        elif verificationResult in ('not_verified', 'unavailable') and certificateVerified is not True:
            message = f'Certification not approved for {productName}. Please provide additional evidence.'
        else:
            message = f'Listing update for {productName}'
        logger.info('SIMULATED PRODUCER NOTIFICATION: %s', message)
        return {}

    logger.info('UC1-01 worker started on %s; four job types registered', address)
    try:
        await worker.work()
    finally:
        await channel.close()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info('Worker stopped by user')
    except Exception:
        logger.exception('Worker stopped because of an error')
        raise
