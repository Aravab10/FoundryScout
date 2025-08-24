import json, os
from ..app.db import SessionLocal, init_db
from ..app import models

def main():
    init_db()
    db = SessionLocal()
    path = os.path.join(os.path.dirname(__file__), "..", "..", "samples", "sample_events.json")
    with open(path, "r") as f:
        data = json.load(f)
    for ev in data:
        if not db.query(models.CompanyEvent).filter(models.CompanyEvent.url == ev["url"]).first():
            db.add(models.CompanyEvent(**ev))
    db.commit()
    print(f"Seeded {len(data)} sample events.")

if __name__ == "__main__":
    main()
