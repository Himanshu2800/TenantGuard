from uuid import uuid4
from sqlalchemy.orm import Session

from app.models.finding import Finding

def generate_findings(db: Session,results: list,tenant_id:str,assessment_id:str):
    findings=[]
    for result in results:
        if result["status"]!="FAIL":
            continue
        existing_finding = db.query(Finding).filter(
            Finding.tenant_id == tenant_id,
            Finding.assessment_id == assessment_id,
            Finding.check_id == result["check_id"],
            Finding.status == "open",
            Finding.resource == result.get("resource","Tenant-wide"),
        ).first()

        if existing_finding:
            continue
        finding = Finding(
            id=str(uuid4()),
            tenant_id=tenant_id,
            assessment_id=assessment_id,
            check_id=result["check_id"],
            resource=result.get("resource","Tenant-wide"),
            title = result["title"],
            severity = result["severity"].lower(),
            status="open",
            evidence=result["evidence"],
            recommendation=result["recommendation"]
        )
        db.add(finding)
        findings.append(finding)
    try:
        db.commit()
        for finding in findings:
            db.refresh(finding)
    except Exception:
        db.rollback()
        raise
    return findings