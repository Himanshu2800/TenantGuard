from app.database import SessionLocal
from app.models import Tenant, Assessment, Finding
from app.services.finding_generator import generate_findings


def test_resource_aware_deduplication():
    db = SessionLocal()

    try:
        tenant_id = "38e41480-7874-42fa-9170-8f08b3ae1139"
        assessment_id = "f3d7b828-e5d2-4a1b-96b9-f2eef3420d69"

        results = [
            {
                "check_id": "M365-001",
                "title": "MFA is not enabled",
                "severity": "high",
                "status": "FAIL",
                "resource": "user1@example.com",
                "evidence": {"mfa_enabled": False},
                "recommendation": "Enable MFA."
            },
            {
                "check_id": "M365-001",
                "title": "MFA is not enabled",
                "severity": "high",
                "status": "FAIL",
                "resource": "user2@example.com",
                "evidence": {"mfa_enabled": False},
                "recommendation": "Enable MFA."
            }
        ]

        first_run = generate_findings(
            db, results, tenant_id, assessment_id
        )

        print("First run:", len(first_run))

        second_run = generate_findings(
            db, results, tenant_id, assessment_id
        )

        print("Second run:", len(second_run))

    finally:
        db.close()


if __name__ == "__main__":
    test_resource_aware_deduplication()