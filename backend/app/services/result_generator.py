from uuid import uuid4
from sqlalchemy.orm import Session
from app.models.assessment_result import AssessmentResult
def generate_assessment_results(db:Session,results:list,tenant_id:str,assessment_id:str):
    saved_results=[]
    processed=set()
    for result in results:
        resource=result.get("resource","Tenant-wide")
        key=(tenant_id,assessment_id,result["check_id"],resource)
        if key in processed:
            continue
        processed.add(key)
        existing=db.query(AssessmentResult).filter(
            AssessmentResult.tenant_id==tenant_id,
            AssessmentResult.assessment_id==assessment_id,
            AssessmentResult.check_id==result["check_id"],
            AssessmentResult.resource==resource
        ).first()
        if existing:
            continue
        assessment_result=AssessmentResult(
            id=str(uuid4()),
            tenant_id=tenant_id,
            assessment_id=assessment_id,
            check_id=result["check_id"],
            title=result["title"],
            severity=result["severity"].lower(),
            status=result["status"],
            resource=resource,
            evidence=result["evidence"],
            recommendation=result["recommendation"]
        )
        db.add(assessment_result)
        saved_results.append(assessment_result)

    return saved_results
