# Camunda Service-task Workers

## Purpose
This folder contains the Python workers for the Bristol Regional Food Network project. They connect to Camunda 8 and handle the service tasks for the Producer Product Listing and Inventory Management use case.

There is one worker for each process.

## Requirements
- Python 3.10 or newer
- Camunda 8 running locally (c8run)

## UC1-01 Product Listing and Verification – `workerPLAV.py`
Handles validating the product details, the organic certificate check, publishing the listing and notifying the producer.

```powershell
pip install pyzeebe
python workerPLAV.py
```

The `Certification` folder has the certification code and tests.

## UC1-02 Inventory and Seasonal Availability – `worker.py`
Handles these job types:

1. validate-product-availability
2. check-stock-quantity
3. mark-product-available
4. mark-product-out-of-stock
5. mark-product-out-of-season
6. notify-producer-availability

```powershell
python worker.py
```

## Running both
Start Camunda first, then run both workers at the same time in two terminals: `workerPLAV.py` for UC1-01 and `worker.py` for UC1-02.