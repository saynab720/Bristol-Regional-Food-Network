# UC1-01 Organic certification verification and exception handling

Service task, worker and exception paths for the "Organic certification claimed?" branch of UC1-01 (Product listing and verification).

Traceability: OC01 to OC04, PG07, CG07 (stakeholder requirements); SD dependencies "Verify organic certificate" and "Review certification"; strategic BPMN message flow "certification".

## What is simulated

No real certification body API exists for this project. `certification_logic.py` simulates one, so each outcome can be demonstrated on demand. In production the check would call the approved UK organic control body for the producer (list on GOV.UK).

| Certificate number entered | Worker result | Path in the process |
|---|---|---|
| `ORG-123456` | `VERIFIED` | Publish with organic badge |
| `ORG-123450` | `NOT_VERIFIED` (expired) | Notify producer of rejected certification, listing not marked organic |
| `ORG-123459` | BPMN error `CERT_SERVICE_UNAVAILABLE` | Boundary event, then manual review by administrator |
| `ABC-1` | `NOT_VERIFIED` (bad format) | Notify producer of rejected certification |
| any, with `SIMULATE_OUTAGE=true` set on the mock service | 503 then BPMN error | Manual review path |
| mock service stopped | Connection refused then BPMN error | Manual review path (best live demo of an outage) |
| worker stopped | Job not picked up | Boundary timer fires after the timeout, then manual review |
| unexpected crash in worker | Job fails, retries drop to 0 | Incident in Operate (technical failure, shown as designed behaviour) |

## Modelling steps in Web Modeler (you draw these yourself)

Build this in your own diagram. The brief treats AI-generated diagrams as plagiarised, so only the worker code is AI-assisted here.

In the **Marketplace System** pool, after the "Information valid?" Yes branch:

1. **Exclusive gateway** `Organic certification claimed?`
   - Yes flow: condition `= organicClaimed`
   - No flow: default flow, goes straight to Publish
2. **Service task** `Verify organic certification`
   - Task definition, job type: `verify-organic-certification`
   - Retries: `3`
   - Output mapping, add one row: Process variable name `organicVerified`, Variable assignment value `= verificationStatus = "VERIFIED"`
3. **Error boundary event** attached to that service task
   - Name `Service unavailable`
   - Error code: `CERT_SERVICE_UNAVAILABLE`
   - Flow goes to step 6
4. **Timer boundary event** (interrupting) attached to the same service task
   - Duration: `PT1M` for the demo (`PT30M` would be realistic)
   - Flow goes to step 6
5. **Exclusive gateway** `Certification verified?` after the service task
   - Yes flow: condition `= verificationStatus = "VERIFIED"`, goes to Publish
   - No: default flow, goes to `Notify producer of rejected certification`
6. **User task** `Review certification evidence manually` (Administrator Review lane)
   - Linked form: `review-certification-evidence`
   - Form field key `approved` (a plain Checkbox)
7. **Exclusive gateway** `Approve listing?`
   - Yes flow: condition `= approved`, sets organic verified (see below), goes to Publish
   - No: default flow, goes to `Notify producer of rejected certification`
8. Rename the old "Service unavailable" gateway. It is no longer needed, because a boundary event replaces it.

For the Yes flow of step 7, put a **zeebe execution listener** or a small **script task** `Record manual approval` before Publish with result variable `organicVerified` and FEEL expression `= true`.

### Fields to add to the product form

Add a Text field for the certificate number, visible only when the organic box is ticked:

- Label `Organic certificate number (e.g. ORG-123456)`
- Key `certificateNumber`
- Conditional, Hide when: `= not(organicClaimed)`
- Required: leave off (validation of the claim happens in the process)

## Process variables

| Variable | Set by | Used by |
|---|---|---|
| `organicClaimed` (boolean) | Enter product details form | Organic claimed gateway |
| `certificateNumber` (string) | Enter product details form | Service task worker |
| `verificationStatus` | Worker | Certification verified? gateway |
| `verificationReason` | Worker | Rejection notification, administrator review form |
| `organicVerified` (boolean) | Output mapping or manual approval | Publish step: show the organic badge only if true (OC03, CG07) |
| `approved` (boolean) | Administrator review form | Approve listing? gateway |

## Run the simulated external certification body

The certification body is a separate process, so the worker calls it over HTTP and a stopped service is a real outage.

1. Terminal 1: `python mock_certification_body.py` (listens on http://localhost:8000)
2. Terminal 2: the worker, below.
3. To demonstrate an outage live, stop terminal 1 (Ctrl+C). The worker gets "connection refused", throws `CERT_SERVICE_UNAVAILABLE`, and the process goes to manual review. Restart terminal 1 to recover.
4. No second terminal? Set `CERT_BODY_MODE=local` and the worker uses the same rules in-process.

## Run the worker

1. Install Python 3.10 or newer, then in this folder: `pip install -r requirements.txt`
2. In Camunda Console, open your cluster, then **API**, then create client credentials. Download or copy them.
3. Set these environment variables (never commit them to Git; add a `.env` to `.gitignore`):
   ```
   ZEEBE_CLUSTER_ID=...
   ZEEBE_CLIENT_ID=...
   ZEEBE_CLIENT_SECRET=...
   ZEEBE_REGION=bru-2
   ```
   For a local cluster, leave `ZEEBE_CLUSTER_ID` unset: the worker uses `localhost:26500` (or `ZEEBE_ADDRESS` if you set it).
4. `python worker.py`
5. Deploy the BPMN from Web Modeler, start an instance, fill in the form with a certificate number from the table above.

Not tested against a live cluster in the session that produced this code. Run the unit tests first (`python -m unittest -v`). If the pyzeebe import or channel call fails, check the pyzeebe documentation for your installed version, since the client API has changed between releases.

## Tests to record as evidence

Screenshot each result in Operate (instance history showing the path taken).

| # | Input | Expected path |
|---|---|---|
| 1 | Organic unticked | Straight to publish |
| 2 | Organic ticked, `ORG-123456` | Verified, publish, `organicVerified = true` |
| 3 | `ORG-123450` | Rejected, `organicVerified` not true, producer notified |
| 4 | `ORG-123459` | Error boundary, manual review, then approve or reject |
| 5 | Stop the worker, wait for the timer | Timer boundary, manual review |
| 6 | Organic ticked, `ABC-1` | Rejected (bad format) |

## Database (SQLite)

The workers share one SQLite file. `schema.sql` defines three tables (`products`, `stock`, `certification_checks`) and `db.py` is the only code that touches them.

- Create it: `python db.py` (also done automatically when the worker starts).
- Location: `food_network.db` next to `db.py`, or set `FOOD_NETWORK_DB` to a path. The `.db` file is git-ignored; only `schema.sql` is committed.
- The certification worker writes one row to `certification_checks` for every check, including outages (status `SERVICE_UNAVAILABLE`), and sets `products.organic_verified` on `VERIFIED` or `NOT_VERIFIED`. Only a masked certificate number is stored. This is the audit trail referred to in the LESP.
- Other workers can use `db.set_stock(...)`, `db.set_status(...)` and `db.upsert_product(...)`.
- Look at the data: `sqlite3 food_network.db "SELECT * FROM certification_checks;"`
- Tests: `python -m unittest -v` (the database tests use a temporary file, never the real one).

## AI use declaration

The worker and unit tests in this folder were drafted with generative AI assistance and reviewed by the group. BPMN models, forms and i* diagrams are the group's own work. Certification section created by Hibo Ahmed. 