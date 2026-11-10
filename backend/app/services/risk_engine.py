from sqlalchemy.orm import Session
from app.models.finding import Finding

SEVERITY_WEIGHTS = {
    "critical": 25,
    "high":15,
    "medium":8,
    "low":3
}
def calculate_finding_risk(severity) -> int:
    severity = severity.lower()
    return SEVERITY_WEIGHTS.get(severity,0)

def calculate_total_risk(findings:list)->int:
    total_risk=0
    for finding in findings:
        if finding.status in ["resolved","ignored"]:
            continue
        total_risk += calculate_finding_risk(finding.severity)
    return min(total_risk,100)
def calculate_tenant_risk(db:Session,tenant_id:str)->str:
    findings = db.query(Finding).filter(
        Finding.tenant_id==tenant_id
    ).all()
    return calculate_total_risk(findings)
