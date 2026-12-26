"""Create the top-level category structure in a local database."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.database import Base, SessionLocal, engine
from app.models import Category


CATEGORIES = [
    ("Living Room", "living-room"),
    ("Bedroom", "bedroom"),
    ("Home Appliances", "home-appliances"),
    ("Technology and Entertainment", "technology-entertainment"),
    ("Home and Office", "home-office"),
]


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        for name, slug in CATEGORIES:
            existing = db.query(Category).filter(Category.slug == slug).first()
            if not existing:
                db.add(Category(name=name, slug=slug))
        db.commit()
        print(f"Seeded {len(CATEGORIES)} top-level categories.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
