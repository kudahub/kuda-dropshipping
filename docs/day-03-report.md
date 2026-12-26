# Day 3 Report

Date: 2026-12-26

## Objectives

- Identify potential South African technology distributor candidates.
- Separate public distribution evidence from fulfilment verification.
- Create the exact data required for supplier qualification.
- Avoid publishing unsupported stock or dropshipping claims.

## Research completed

- Added Syntech, Rectron, Tarsus Distribution and Mustek as unverified candidates.
- Recorded official public URLs and evidence notes.
- Distinguished channel partnership from direct-to-customer fulfilment.
- Added a supplier evidence checklist and qualification sequence.
- Added a supplier-candidate CSV importer.
- Added API validation requiring an evidence URL before direct fulfilment can be confirmed.
- Added tests for the supplier evidence guard.

## Supplier status

No candidate is verified for dropshipping or direct fulfilment.
No candidate should receive a product listing or stock claim until written
confirmation is received.

## Development next

- Extend the supplier API with evidence and verification timestamps.
- Add a CSV supplier-candidate importer.
- Add tests preventing an unverified supplier from qualifying as publishable.
- Add a supplier comparison view to the internal system.

## External actions requiring approval

- Contact each candidate.
- Submit reseller or dealer applications.
- Request trade pricing or stock feeds.
- Send a sample or place a fulfilment test order.
