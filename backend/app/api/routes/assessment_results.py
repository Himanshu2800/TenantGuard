from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.tenant import Tenant
from app.models.assessment import Assessment
from app.models.assessment_result import AssessmentResult
from app.schemas.assessment_result import AssessmentResultResponse
router=APIRouter(tags=["Assessment Results"])

@router.get("/tenants/{tenant_id}/assessments/{assessment_id}/results",response_model=list[AssessmentResultResponse])
def get_assessment_results(tenant_id:str,assessment_id:str,db:Session=Depends(get_db)):
    tenant=db.query(Tenant).filter(Tenant.id==tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404,detail="Tenant not found")
    assessment=db.query(Assessment).filter(Assessment.id==assessment_id,Assessment.tenant_id==tenant_id).first()
    if not assessment:
        raise HTTPException(status_code=404,detail="Assessment not found")
    return db.query(AssessmentResult).filter(AssessmentResult.tenant_id==tenant_id,AssessmentResult.assessment_id==assessment_id).all()