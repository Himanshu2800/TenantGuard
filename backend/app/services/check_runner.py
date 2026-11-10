from sqlalchemy.orm import Session
from app.checks.mfa_check import MFACheck
from app.checks.legacy_auth_check import LegacyAuthCheck
from app.services.finding_generator import generate_findings
def run_checks(configuration: dict) -> list:
    checks = [
        MFACheck(),
        LegacyAuthCheck()
    ]
    results = []
    for check in checks:
        result = check.execute(configuration)
        if isinstance(result, list):
            results.extend(result)
        else:
            results.append(result)
    return results
def run_assessment(
    db: Session,
    configuration: dict,
    tenant_id: str,
    assessment_id: str
):
    results = run_checks(configuration)
    findings = generate_findings(
        db=db,
        results=results,
        tenant_id=tenant_id,
        assessment_id=assessment_id
    )
    return {
        "results": results,
        "findings_created": len(findings)
    }