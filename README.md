# Kuda Dropshipping

A South African home and technology e-commerce foundation built around low-inventory,
supplier-direct fulfilment.

## Technology

- **API:** Python, FastAPI, SQLAlchemy
- **Database:** PostgreSQL in production; SQLite for local development
- **Web:** React / Vite
- **Analytics:** Python, Pandas and SQL
- **Infrastructure:** Docker Compose for repeatable local development

## Repository layout

```text
backend/       FastAPI application, database models and tests
frontend/      React storefront and internal management UI
docs/          Research, operations, finance and day reports
data/          Seed data and documented research sources
scripts/       Repeatable development and data jobs
```

## Day 1 status

The repository baseline and API data model skeleton are being established first.
No supplier or product should be treated as verified until it has evidence in
the supplier and product records.

## Local start

```powershell
cd backend
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn app.main:app --reload
```

```powershell
cd frontend
npm install
npm run dev
```

The API uses SQLite by default. Set `DATABASE_URL=postgresql+psycopg://...`
for PostgreSQL. Docker was not available in the Day 1 environment.

