# Camunda Service-task Worker

## Purpose
This folder contains the Python worker for the Bristol Regional Food Network project.

The worker connects to Camunda 8 and handles service tasks for the Producer Product Listing and Inventory Management use case.

## Inventory and Seasonal Availability

The worker will handle these job types:

1. validate-product-availability
2. check-stock-quantity
3. mark-product-available
4. mark-product-out-of-stock
5. mark-product-out-of-season
6. notify-producer-availability

## Requirements

- Python 3.10 or newer
- Camunda 8 running locally

## Running the worker

```powershell
python worker.py

## Product Listing and Verification (UC1-01)

UC1-01 has its own worker: `workerPLAV.py`.

It handles validating the product details, the organic certificate check, publishing the listing and notifying the producer.

```powershell
pip install pyzeebe
python workerPLAV.py
```

The Certification folder has the certification code and tests.

Run both workers at the same time: `worker.py` for UC1-02 and `workerPLAV.py` for UC1-01.
