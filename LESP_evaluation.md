# Legal, ethical, social and professional evaluation: UC1 Product listing and inventory

Bristol Regional Food Network. Scope: the whole group's Use Case 1. UC1-01 covers product listing, validation, organic certification and administrator review. UC1-02 covers inventory, stock updates, seasonal availability and producer notifications.

**Draft note for the group:** this is a starting draft written from the certification part outwards. Every member must rewrite their own rows in their own words, delete anything they cannot explain, and fill in the bracketed items. Rows marked [UC1-02] were added for the inventory and seasonal availability part and need the owner of that part to check them against what was actually built. In the demo you must be able to justify each row.

## 1. Who is affected

| Actor (from the i* SD) | What they depend on the system for | Main LESP exposure |
|---|---|---|
| Producer | Easy product listing, listing published, fair treatment of organic claims | Personal data of sole traders, automated rejection of claims, digital exclusion |
| Customer | Accurate product information, allergens correctly declared | Allergen safety, misleading organic claims |
| Organic certification body | Receives certificate details, returns result | Sharing data with a third party, reliability of its response |
| Marketplace Administrator | Reviews unverifiable claims | Accountability for manual decisions |
| Bristol Regional Food Network (operator) | Trusted catalogue, commission payment | Legal liability, reputation |
| Food safety regulator | Compliance with food information rules | Enforcement |

## 2. Legal

| Issue | Law or standard | Where it shows up in our system | Decision |
|---|---|---|---|
| Producer personal data (names, contact, certificate numbers) | UK GDPR and Data Protection Act 2018. Seven principles: lawfulness, purpose limitation, data minimisation, accuracy, storage limitation, integrity and confidentiality, accountability (ICO) | Product form, process variables in Camunda, worker logs | Collect only the fields the process needs. Mask certificate numbers in worker logs. Keep credentials out of the repository. Camunda process history gives an audit trail (accountability). Process variables should be deleted or archived when no longer needed (storage limitation) [state your retention choice]. |
| Accuracy of product data | UK GDPR accuracy principle | Validate product details script task and loop back to the producer | Reject invalid prices, stock and missing fields. The producer corrects, rather than the system guessing. |
| Automated decisions about producers | UK GDPR automated decision-making rules. Article 22 was replaced by Articles 22A to 22D under the Data (Use and Access) Act 2025, with safeguards for significant decisions | Automatic rejection of an organic claim could affect a sole trader's business | Treat a rejection as an automated decision with meaningful consequences. Service outage and unclear cases route to a human administrator. The producer is told the reason (verificationReason) and can resubmit or contest. |
| Organic claims | Organic Products Regulations 2009. Only products certified by an approved UK organic control body can be described as organic (GOV.UK) | Certification service task and the `organicVerified` variable | The organic badge appears only when verification succeeds or an administrator confirms it (requirement OC03: do not mark a product as verified unless the check succeeds). |
| Misleading customers | Digital Markets, Competition and Consumers Act 2024, Part 4 (unfair commercial practices, replaced the Consumer Protection from Unfair Trading Regulations 2008 from 6 April 2025) | Catalogue display of organic and allergen information | Unverified claims are never shown as verified. Inaccurate listings are not published. |
| Allergen information | Food Information Regulations 2014 (enforcing the retained food information rules). The 14 main allergens must be declared for pre-packed food | Allergens field is required, with "None" as an explicit answer | Producers must make an explicit declaration. The platform does not decide which allergens a product contains, so responsibility stays with the producer, but the system blocks listings with no declaration. [Check whether the marketplace is a "food business operator" for your scenario.] |
| [UC1-02] Accuracy of availability and stock | DMCC Act 2024 Part 4 (misleading actions and omissions) and the UK GDPR accuracy principle | Tasks validate product availability, check stock quantity, mark available, mark out of stock, mark out of season | A product is shown as available only while stock is above zero and the date is inside its availability period. The status is changed automatically by the process, not left to chance, so customers are not shown goods the producer cannot supply. [Confirm the exact rules in the group's worker.] |
| [UC1-02] Seasonal and origin claims | Food Information Regulations 2014 (origin information where its omission would mislead) and DMCC Act 2024 Part 4 | Availability period set by the producer, "Check allergens and origin" customer task | A "seasonal" or "local" description relies on what the producer declares. The platform records the availability period but does not verify origin, so responsibility for the claim stays with the producer. [State whether the group checks origin anywhere.] |
| Marketing messages | Privacy and Electronic Communications Regulations 2003 (PECR) | Notification tasks (errors, rejection, publication, stock reminders, availability updates) | Notifications are service messages about the producer's own listing or stock. Do not add promotional content to them without consent. |
| Registration | ICO data protection fee (lecture) | Operator obligation | Note for deployment, not modelled. |

## 3. Ethical

| Issue | Reasoning | Design response |
|---|---|---|
| Fairness of automated checks | A rule such as "price must be above zero" is simple, but any rule can exclude legitimate cases (free samples, unusual units). Algorithmic intent can be lost in translation if users never test it (Baxter, 2021, from the lecture). | Validation rules come from stakeholder requirements. Test the rules with producers (user acceptance testing). Keep error messages specific so a producer can fix the problem. |
| Human oversight | Over-reliance on automation is a recurring risk in the lecture case studies. | Manual review path for outage and unverifiable cases. The administrator decides, and the decision is recorded in the process history. |
| Honesty about what is simulated | The certification check is a simulation, not a real control body. | State this in the demo and the README. Never present simulated results as real verification. |
| Trust of customers | Customers rely on the organic badge and allergen information. | Strict rule: badge only after a successful check or administrator approval. |
| Small producers | Complex forms can disadvantage less technical producers. | Plain-language labels, instructions such as "write None if there are none", and one correction loop rather than starting again. |
| [UC1-02] Automatic marking as unavailable | If a producer forgets to update stock, automatically marking the product out of stock protects customers but costs the producer sales for something that may be a small oversight. | The marketplace reminds the producer to update stock before the status changes, and tells the producer when the status has changed so it can be corrected quickly. |
| [UC1-02] Reminder load on producers | Frequent reminders increase admin effort for sole traders (the "Low admin effort" softgoal in the SR). | Send reminders only when stock or the availability period needs attention, and keep each message short and specific. [State the reminder rule used.] |
| [UC1-02] Fair visibility of seasonal products | A strict availability period could hide a product that is in fact still available. | The producer sets the period themselves and can change it, so the system follows the producer's own information and does not override it. |

## 4. Social

- **Local economy:** the marketplace exists to help regional producers reach customers. A badly designed rejection flow harms the people it is meant to help.
- **Accessibility and inclusion:** forms should meet WCAG 2.2 (perceivable, operable, understandable, robust). Camunda Forms provide labels, required markers and keyboard navigation, but check contrast and error messages in Tasklist [record your check]. Not every producer has reliable internet or devices, so a phone or paper route may be needed beyond this prototype.
- **Sustainability:** the platform supports the network's sustainability goals by making verified organic and seasonal products visible, which depends on the verification being trustworthy.
- **[UC1-02] Food waste and customer trust:** accurate stock and season information means customers are not offered products that are not available, and producers can plan what they list. Customers who are repeatedly shown unavailable products lose trust in the network and in local food.
- **[UC1-02] Seasonality:** recording availability periods supports seasonal eating, which is part of what makes regional food distinctive. It only works if producers keep the periods current.

## 5. Professional

- **BCS Code of Conduct:** public interest (do not mislead customers about organic or allergens), professional competence and integrity (test before release, be honest about limits), duty to relevant authority (comply with the legislation above), duty to the profession (credit sources and own work).
- **Quality practice:** unit tests for the worker logic, process-level test cases with evidence, version control history, and documented variables and decisions in the repository.
- **Use of generative AI:** the brief allows AI in code development if the usage is declared and understood. [Each member states their own use here.] For the certification part, AI was used to draft the worker, the simulated certification service and their tests (worker/certification/), and to suggest content and wording for this evaluation. It was also consulted for guidance on i* notation. All i* and BPMN models were drawn by hand by team members. AI output was reviewed, run and edited by the author, and each team member can explain how their own sections work.
- **Security:** no credentials are stored in the repository. Cluster connection settings are read from environment variables, and `.env` files are excluded by `.gitignore`.

## 6. Tensions we had to resolve

| Tension | Option A | Option B | Our choice and why |
|---|---|---|---|
| Ease of listing vs accuracy | Let any listing through quickly | Block until every field is valid | Block invalid listings. Customer safety and legal accuracy outweigh convenience. The correction loop keeps effort low. |
| Automation vs fairness | Auto-reject unverified claims | Always send to a human | Auto-reject clear failures with a stated reason. Uncertain cases (service unavailable) go to a human. |
| Transparency vs privacy | Show full certificate details publicly | Show only a verified badge | Badge only, to limit disclosure of producer data. |
| Speed vs reliability | Publish while the check is pending | Hold until a result or review | Hold. Publishing an unverified organic claim risks a misleading practice. |
| [UC1-02] Producer control vs accurate availability | Leave status entirely to the producer | Let the process change status automatically | Automatic changes, preceded by a reminder, because stale availability misleads customers. The producer is always informed and can correct it. |
| [UC1-02] Reminders vs admin burden | Remind often so stock stays accurate | Remind rarely to avoid annoying producers | Remind only when needed, because accuracy matters, but low admin effort is a stated producer goal. |

## 7. Traceability to the models

| Issue | Requirement IDs | i* element | BPMN element | Implementation |
|---|---|---|---|---|
| Organic claim integrity | OC02, OC03, CG07, PG07 | Dependency: Verify organic certificate (Network to Certification body) | Service task Verify organic certification, gateway Certification verified? | `worker.py`, `organicVerified` |
| Outage handling | OC04 | Dependency: Review certification | Error boundary, timer boundary, user task Review certification evidence manually | `CERT_SERVICE_UNAVAILABLE` |
| Accurate product information | Producer and customer requirements on accuracy | Quality: Accurate product information | Script task Validate product details | FEEL expression, `validationResult` |
| Allergen declaration | Customer allergen requirement | Dependency: Allergens correctly declared | Form field `allergens` (required) | Camunda Form and validation script |
| Data minimisation and accountability | UK GDPR principles | Softgoal: [your privacy or trust softgoal] | All user tasks | Fields kept to the minimum, masked logging, Operate history |
| [UC1-02] Producer updates stock | [stock requirement IDs] | Dependency: Update stock quantity (Network depends on Producer) | [BPMN task that checks stock] | Worker tasks check-stock-quantity, validate-product-availability |
| [UC1-02] Availability period | [seasonal requirement IDs] | Dependency: Set availability period (Network depends on Producer) | [BPMN task for seasonal check] | Worker task mark-product-out-of-season |
| [UC1-02] Product status and confirmation | [availability requirement IDs] | Dependencies: Product status correct, Update confirmation (Producer depends on Network) | [BPMN notify and mark tasks] | Worker tasks mark-product-available, mark-product-out-of-stock, notify-producer-availability |
| [UC1-02] Stock update reminder | [reminder requirement IDs] | Dependency: Stock update reminder (Producer depends on Network) | [BPMN reminder task] | Worker task notify-producer-availability |

## 8. Limitations to be honest about in the demo

- Certification is simulated.
- No real user identity or authorisation beyond Camunda's own login.
- Retention and deletion of process data are not implemented in this prototype.
- Accessibility was checked in the Camunda form renderer only.
- [UC1-02] Stock levels depend on producers entering them correctly. The system cannot detect a wrong but valid number.
- [UC1-02] Origin and "local" claims are taken from the producer's declaration and are not verified.


## References (UWE Harvard, check formats and access dates before submitting)


- BCS (2022) *BCS Code of Conduct for members*. Available at: https://www.bcs.org/membership-and-registrations/become-a-member/bcs-code-of-conduct/ (Accessed: [09/12/2026]).
- Data (Use and Access) Act 2025, section 80 (automated individual decision-making). Available at: https://www.legislation.gov.uk/ukpga/2025/18/section/80 (Accessed: [09/12/2026]).
- Digital Markets, Competition and Consumers Act 2024, Part 4, Chapter 1. Available at: https://www.legislation.gov.uk (Accessed: [09/12/2026]).
- Food Information Regulations 2014 (SI 2014/1855). Available at: https://www.legislation.gov.uk (Accessed: [09/12/2026]).
- Food Standards Agency (2024) *Allergen labelling for food manufacturers*. Available at: https://www.food.gov.uk/business-guidance/allergen-labelling (Accessed: [10/12/2026]).
- GOV.UK (n.d.) *Organic food: labelling and advertising rules*. Available at: https://www.gov.uk/guidance/organic-food-labelling-rules (Accessed: [10/12/2026]).
- Information Commissioner's Office (n.d.) *Automated decision-making, including profiling*. Available at: https://ico.org.uk/for-organisations/adm/ (Accessed: [10/12/2026]).
- Organic Products Regulations 2009 (SI 2009/842). Available at: https://www.legislation.gov.uk/uksi/2009/842 (Accessed: [10/12/2026]).
- UK GDPR, Article 5 (principles) and the Data Protection Act 2018, via the ICO. Available at: https://ico.org.uk (Accessed: [10/12/2026]).
- W3C (2023) *Web Content Accessibility Guidelines (WCAG) 2.2*. Available at: https://www.w3.org/TR/WCAG22/ (Accessed: [10/12/2026]).
- Baxter (2021), cited in the UWE guest lecture "Ethical and Legal Responsibilities" (Im, UWE Bristol). Look up the original source before citing.
