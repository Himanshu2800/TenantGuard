from app.database import SessionLocal
from app.models import Finding

db = SessionLocal()

try:
    deleted = db.query(Finding).filter(
        Finding.tenant_id == "38e41480-7874-42fa-9170-8f08b3ae1139",
        Finding.assessment_id == "f3d7b828-e5d2-4a1b-96b9-f2eef3420d69",
        Finding.resource.in_([
            "user1@example.com",
            "user2@example.com"
        ])
    ).delete(synchronize_session=False)

    db.commit()
    print(f"Deleted test findings: {deleted}")

except Exception:
    db.rollback()
    raise

finally:
    db.close()