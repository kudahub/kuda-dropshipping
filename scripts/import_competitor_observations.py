"""Import evidence-backed competitor observations from the reviewed CSV."""

import csv
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.database import Base, SessionLocal, engine
from app.models import CompetitorPrice


CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "competitor-observations.csv"


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    inserted = 0
    try:
        with CSV_PATH.open("r", encoding="utf-8", newline="") as source:
            for row in csv.DictReader(source):
                existing = (
                    db.query(CompetitorPrice)
                    .filter(
                        CompetitorPrice.competitor == row["competitor"],
                        CompetitorPrice.product_name == row["product_name"],
                        CompetitorPrice.observed_at == date.fromisoformat(row["observed_at"]),
                    )
                    .first()
                )
                if existing:
                    continue
                db.add(
                    CompetitorPrice(
                        competitor=row["competitor"],
                        product_name=row["product_name"],
                        price=Decimal(row["price"]),
                        product_url=row["product_url"] or None,
                        observed_at=date.fromisoformat(row["observed_at"]),
                        source_notes=row["source_notes"] or None,
                    )
                )
                inserted += 1
        db.commit()
        print(f"Imported {inserted} competitor observations.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
