# POPIA and Customer Data Controls

## Day 5 data minimum

Collect only:

- Customer name
- Email address
- Phone number
- Delivery address
- Province and postal code
- Order and fulfilment history
- Marketing consent, only if separately selected

Do not collect passwords or payment-card data in the application database.
Payment information must remain with the approved payment processor.

## Controls

- Separate transactional data from marketing consent.
- Keep evidence and source records outside customer order records.
- Use HTTPS and encrypted production database storage.
- Avoid unnecessary account or analytics tracking.
- Provide correction and deletion procedures.
- Define supplier and payment-processor sharing as a data-processing purpose.
- Apply a retention schedule before launch.
- Secure admin access and maintain access logs.

## Launch blocker

No production customer data should be collected until the hosting, processor,
privacy notice, operator terms and retention schedule are reviewed.
