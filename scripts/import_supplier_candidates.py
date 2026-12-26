"""Import unverified supplier candidates from a reviewed CSV."""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.database import Base, SessionLocal, engine
from app.models import Supplier


CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "supplier-candidates.csv"


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    inserted = 0
    try:
        with CSV_PATH.open("r", encoding="utf-8", newline="") as source:
            for row in csv.DictReader(source):
                existing = db.query(Supplier).filter(Supplier.name == row["name"]).first()
                if existing:
                    continue
                db.add(
                    Supplier(
                        name=row["name"],
                        website_url=row["website_url"] or None,
                        direct_fulfilment_confirmed=False,
                        evidence_url=row["evidence_url"] or None,
                        evidence_notes=(
                            f"{row['evidence_notes']} "
                            f"Verification status: {row['verification_status']}. "
                            f"Follow-up: {row['follow_up_required']}"
                        ),
                    )
                )
                inserted += 1
        db.commit()
        print(f"Imported {inserted} unverified supplier candidates.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
