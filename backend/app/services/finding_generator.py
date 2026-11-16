from uuid import uuid4
from sqlalchemy.orm import Session
from app.models.finding import Finding

def generate_findings(db:Session,results:list,tenant_id:str,assessment_id:str):
    findings=[]
    processed=set()
    for result in results:
        if result["status"]!="FAIL":
            continue
        resource=result.get("resource","Tenant-wide")
        key=(tenant_id,assessment_id,result["check_id"],resource)
        if key in processed:
            continue
        processed.add(key)
        existing=db.query(Finding).filter(
            Finding.tenant_id==tenant_id,
            Finding.assessment_id==assessment_id,
            Finding.check_id==result["check_id"],
            Finding.resource==resource
        ).first()
        if existing:
            continue
        finding=Finding(
            id=str(uuid4()),
            tenant_id=tenant_id,
            assessment_id=assessment_id,
            check_id=result["check_id"],
            resource=resource,
            title=result["title"],
            severity=result["severity"].lower(),
            status="open",
            evidence=result["evidence"],
            recommendation=result["recommendation"]
        )
        db.add(finding)
        findings.append(finding)

    return findings
