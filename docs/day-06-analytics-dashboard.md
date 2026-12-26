# Day 6: Analytics and Reporting

## API reports

- `/analytics/summary`
- Published and draft product counts
- Confirmed and candidate supplier counts
- Customer count
- Order count
- Paid order count
- Paid revenue
- Unpaid order value

## Dashboard

The React dashboard displays a launch snapshot and fails safely when the local API
is unavailable.

## Reporting rules

- Paid revenue is recorded only when payment status is `paid`.
- Unpaid order value is not revenue.
- Search interest and competitor catalogue counts are not sales data.
- Supplier and stock counts exclude unverified candidates.
