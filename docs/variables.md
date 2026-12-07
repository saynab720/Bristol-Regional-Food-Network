# Process variables (UC1)
 
One agreed list of variable names for **forms, gateways and the worker**.
If a name here and a name in a form key, gateway condition or the worker don't match exactly (including capitals), the process will break. Change a name here first, then everywhere else.
 
## UC1-01 – Product listing and verification
 
| Variable | Type | Set by | Used by |
|---|---|---|---|
| `productName` | text | Enter product details form | worker, notifications |
| `description` | text | Enter product details form | validation |
| `category` | text (Vegetables, Dairy, Bakery, Preserves, Seasonal specialities) | form (dropdown) | validation |
| `price` | number (£) | form | validation |
| `stockQuantity` | number | form | validation, UC1-02 |
| `availableFrom` | date (YYYY-MM-DD) | form | validation, UC1-02 |
| `availableTo` | date (YYYY-MM-DD) | form | validation, UC1-02 |
| `farmOrigin` | text | form | validation |
| `harvestDate` | date | form | validation |
| `bestBefore` | date | form | validation |
| `allergens` | list of text (UK 14 allergens or "None") | form (checklist) | validation |
| `organicClaimed` | true/false | form (checkbox) | "Organic claimed?" gateway |
| `certificateNumber` | text | form (shown only if organic) | certificate check |
| `detailsValid` | true/false | worker: Validate product details | "Details valid?" gateway |
| `validationErrors` | text | worker: Validate product details | Fix product details form |
| `certificateVerified` | true/false | worker: Check organic certificate, **or** admin in Review certification manually form | "Certificate verified?" gateway |
| `verificationResult` | text: `"verified"`, `"not_verified"` or `"unavailable"` | worker: Check organic certificate | "Verification result?" gateway |
| `withdraw` | true/false | Fix or withdraw product form | "Withdraw?" gateway |
| `adminNotes` | text | Review certification manually form | record of decision |
| `productId` | text | worker: Publish product | UC1-02, notifications |
 
## UC1-02 – Inventory and seasonal availability
 
| Variable | Type | Set by | Used by |
|---|---|---|---|
| `productId` | text | passed in from UC1-01 / form | worker |
| `productName` | text | form | notifications |
| `stockQuantity` | number | Update stock form | "Stock above zero?" gateway |
| `availableFrom` | date | Update stock form | "Within season?" gateway |
| `availableTo` | date | Update stock form | "Within season?" gateway |
| `availabilityStatus` | text (available / out of stock / out of season) | worker | notifications |
 
## Job types (service tasks)
 
| Service task | Job type |
|---|---|
| Validate product details | `validate-product-details` |
| Notify producer (both models) | `notify-producer` |
| Check organic certificate | `check-organic-certificate` |
| Publish product | `publish-product` |
| Save stock update | `save-stock-update` |
| Set product available | `set-product-available` |
| Set product out of stock | `set-product-out-of-stock` |
| Set product out of season | `set-product-out-of-season` |
 
UC1-02 as drawn by the team uses these job types instead (the worker handles both sets): `publish-producer-availability-update`, `validate-product-availability`, `check-stock-quantity`, `mark-product-available`, `mark-product-out-of-stock`, `mark-product-out-of-season`, `notify-producer-availability`.
 
## Error codes
 
| Boundary event | Error code |
|---|---|
| Service unavailable (on Check organic certificate) | `CERT_SERVICE_UNAVAILABLE` |
 
Only needed if the model uses an error boundary event. Our product-listing model uses the *Verification result?* gateway instead, so the worker sets `verificationResult = "unavailable"` by default.