"""Auto-seed on first run."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.database import SessionLocal, engine, Base
from app.models import Herb
from data.seed_data import seed


def run_seed():
    """Create tables and populate with demo data if database is empty."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        from app.models import Herb
        count = db.query(Herb).count()
        if count == 0:
            seed()
            print("Database seeded successfully.")
        else:
            print(f"Database already has {count} herbs. Skipping seed.")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
