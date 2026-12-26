"""Seed the complete reviewed category taxonomy from the local CSV."""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.database import Base, SessionLocal, engine
from app.models import Category


CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "category-taxonomy.csv"


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    inserted = 0
    try:
        with CSV_PATH.open("r", encoding="utf-8", newline="") as source:
            rows = list(csv.DictReader(source))
        for row in rows:
            existing = db.query(Category).filter(Category.slug == row["slug"]).first()
            if existing:
                continue
            parent = None
            if row["parent_slug"]:
                parent = db.query(Category).filter(Category.slug == row["parent_slug"]).first()
            db.add(Category(name=row["name"], slug=row["slug"], parent=parent))
            inserted += 1
        db.commit()
        print(f"Seeded {inserted} category entries.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
