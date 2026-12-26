# Day 5: Ordering and Fulfilment Workflow

Date: 2026-12-26

## Implemented

- Customer creation or reuse.
- Order creation from published products.
- Server-calculated subtotal and total.
- Stock reservation at order creation.
- Payment status transitions.
- Fulfilment creation after payment confirmation.
- Fulfilment status and tracking updates.
- Pre-dispatch cancellation with stock restoration.
- Fulfilment and returns procedure.
- POPIA data-minimisation baseline.

## Payment boundary

The API tracks payment status but is not a payment gateway integration.
No card details are stored.
No fulfilment is exposed until payment status is `paid`.

## Testing requirements

- Published product receives an order.
- Unpublished product is rejected.
- Insufficient stock is rejected.
- Payment must precede fulfilment.
- Cancellation before dispatch restores stock.
- Cancelled/dispatched/delivered state transitions are constrained.
- Total is server-calculated.
