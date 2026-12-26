# Day 2 Report

Date: 2026-12-26

## Objectives

- Establish an evidence-led market benchmark.
- Add competitor-price records to the API.
- Identify what can and cannot be concluded from accessible public sources.
- Keep all supplier and product claims unverified until evidence is attached.

## Development completed

- [x] Added `CompetitorPriceCreate` and `CompetitorPriceOut` API schemas.
- [x] Added duplicate-safe competitor-price creation.
- [x] Added filtering for competitor and product-name observations.
- [x] Added API tests for creation and duplicate rejection.
- [x] Added dated CSV observations for accessible Incredible Connection listings.
- [x] Added a structured Day 2 research plan.
- [x] Added an idempotent CSV import script for competitor observations.

## Research completed

- Incredible Connection's public air-fryer search returned 57 matches and showed
  35 of the initial result set.
- The first 14 visible rows included Defy, Kenwood, Bennett Read, Russell Hobbs,
  Hisense, Milex and Orion.
- Visible sale prices in the captured rows ranged from R699 to R1,699.
- Incredible Connection's public laptop search reported 1,156 matches. This is
  catalogue breadth, not sales demand.
- Takealot returned HTTP 403 to automated fetching.
- Makro redirected to a human-verification page.
- Builders returned a loading shell.
- HomeChoice returned HTTP 404 for the tested search route.

## What must not be concluded

- Search-result totals are not sales volumes.
- One retailer's displayed prices are not a market average.
- A public listing is not proof of supplier fulfilment or dropshipping support.
- "Add to cart" or in-stock wording is not retained unless separately captured.
- Blocked pages do not establish that a retailer has or lacks a product.

## Remaining Day 2 tasks

- Verify delivery terms and location-based shipping estimates.
- Review official returns and warranty policies.
- Compare at least two more retailers through permitted public access.
- Review public source data for products across furniture and appliances.
- Seed competitor observations only after API tests are executable.

## Launch status

No market sales claim or supplier is considered verified.
No product is publishable based on these observations alone.
