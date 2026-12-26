# Fulfilment and Returns Procedure

## Order states

- `pending`: order created and stock reserved.
- `confirmed`: payment confirmed.
- `payment_failed`: payment did not complete.
- `cancelled`: order cancelled before dispatch.
- `refunded`: payment and, where applicable, goods refund completed.

## Fulfilment states

- `pending`
- `submitted`
- `dispatched`
- `delivered`
- `cancelled`
- `failed`

## Payment rule

No fulfilment request may be submitted while payment is unpaid or pending.

## Cancellation rule

Before dispatch, restore reserved stock. Once dispatched or delivered, cancellation
must be handled through a return or refund process and not an automatic stock
release.

## Returns and damaged goods

1. Record the reason and supporting photographs.
2. Confirm whether the supplier or courier caused the issue.
3. Confirm warranty, return-window and cost responsibility.
4. Obtain supplier return authorisation.
5. Record the replacement, refund or repair outcome.
6. Restore stock only after an approved physical or warehouse confirmation.

This procedure is not legal advice and must be aligned with South African
Consumer Protection Act obligations and the final supplier terms.
