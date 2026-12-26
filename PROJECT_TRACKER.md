# Project Tracker

Last updated: 2026-12-26

## Completed

- [x] Confirmed the workspace is a new project
- [x] Established repository structure
- [x] Created a shared product and supplier domain model
- [x] Added local SQLite and PostgreSQL-ready configuration
- [x] Confirmed Python 3.14.7, Node.js 26.13.1 and Git 2.55.0
- [x] Built the React/Vite storefront successfully
- [x] Initialised the Git repository and staged the baseline
- [x] Began the Day 2 evidence-led market benchmark
- [x] Started the Day 3 supplier and fulfilment evidence review
- [x] Added supplier-candidate imports and fulfilment evidence validation
- [x] Added the full category taxonomy
- [x] Added inventory and publication guards
- [x] Added delivery and cash-flow calculators
- [x] Added order, payment and fulfilment workflow prototypes
- [x] Added POPIA and returns procedures
- [x] Added analytics summary API and React dashboard
- [x] Added launch-readiness checklist and preflight
- [x] Passed 12 backend tests
- [x] Built the React/Vite frontend successfully

## In progress

- [ ] Complete FastAPI dependency verification
- [ ] Run backend tests
- [ ] Start and test the API server
- [ ] Complete delivery, returns and warranty benchmark evidence

## Outstanding

- [ ] Complete South African market research evidence
- [ ] Complete supplier shortlist and fulfilment evidence
- [ ] Product seed catalogue with verified suppliers
- [ ] Profit and delivery calculators with quoted rates
- [ ] Storefront prototype completion
- [ ] Order and fulfilment workflow payment integration
- [ ] Customer and POPIA controls production review
- [ ] Launch-readiness assessment

## Blockers

- Docker is not installed in this environment.
- PostgreSQL Docker service is unavailable.
- Backend is locally verified with SQLite only.
- Supplier verification requires external, evidence-based research and user approval
  before committing or publishing.
- Payment processor, domain, hosting and public launch approval are outstanding.

## Decisions

| Decision | Rationale | Status |
|---|---|---|
| FastAPI + SQLAlchemy | Fits the Python backend requirement and supports PostgreSQL | Adopted |
| SQLite for local development | Avoids cost and setup overhead; PostgreSQL stays the production target | Adopted |
| React + Vite for the UI | Fast, low-cost local development with a clear React path | Adopted |
| No real product or supplier seed data | Unverified data must not be presented as available | Adopted |

## Files created

- `README.md`
- `PROJECT_TRACKER.md`
- `docs/day-01-report.md`
- `docs/market-research-template.md`
- `backend/`
- `frontend/`

## Next actions

1. Start the API and run tests.
2. Confirm Python, Node and Docker availability.
3. Record market sources in the research template.
4. Add the first authorised supplier only after evidence is captured.

