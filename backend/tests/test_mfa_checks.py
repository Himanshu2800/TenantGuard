from app.database import SessionLocal
from app.models import Tenant, Assessment, Finding
from app.services.check_runner import run_assessment


def test_mfa_checks():
    db = SessionLocal()

    try:
        configuration = {
            "users": [
                {
                    "user": "user1@example.com",
                    "mfa_enabled": False,
                    "legacy_auth_enabled": True
                },
                {
                    "user": "user2@example.com",
                    "mfa_enabled": True,
                    "legacy_auth_enabled": False
                },
                {
                    "user": "user3@example.com",
                    "mfa_enabled": None,
                    "legacy_auth_enabled": None
                }
            ]
        }

        result = run_assessment(
            db=db,
            configuration=configuration,
            tenant_id="38e41480-7874-42fa-9170-8f08b3ae1139",
            assessment_id="f3d7b828-e5d2-4a1b-96b9-f2eef3420d69"
        )

        print(result)

    finally:
        db.close()


if __name__ == "__main__":
    test_mfa_checks()