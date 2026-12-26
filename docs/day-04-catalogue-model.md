# Day 4: Catalogue and Financial Model

Date: 2026-12-26

## Catalogue taxonomy

The catalogue covers the full requested scope:

- Living Room
- Bedroom
- Home Appliances
- Technology and Entertainment
- Home and Office

Subcategories are included in `data/category-taxonomy.csv`. No named product or
brand is seeded until a supplier cost, stock check and fulfilment evidence exist.

## Product publication rules

A product can be published only when it has:

1. A supplier.
2. Confirmed direct fulfilment.
3. A supplier evidence URL.
4. Supplier cost and retail price.
5. Positive confirmed inventory.

Draft products may exist in the system while they are being researched.

## Financial assumptions

The profit calculator includes:

- Supplier cost
- Delivery cost
- Payment fee rate
- Refund allowance
- Monthly fixed cost

Example conservative default:

- Payment fee: 2.9%
- Refund allowance: 3%
- Delivery: enter a measured or quoted cost

These are assumptions, not supplier or processor quotes.

## Delivery estimate

The delivery endpoint calculates:

- Billable weight as the higher of actual and volumetric weight
- Base fee plus per-kilogram charge
- Multipliers for local, regional and national zones

No delivery fee is marketed until a supplier or courier provides a quote.

## Cash-flow model

Monthly closing cash is:

Opening cash
+ monthly revenue
- cost of goods
- delivery
- payment fees
- fixed operating cost
- refunds
