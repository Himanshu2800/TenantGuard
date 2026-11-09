from uuid import uuid4
from datetime import datetime,timezone
from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.assessment import Assessment
from app.models.tenant import Tenant
from app.schemas.assessment import AssessmentResponse

router = APIRouter(tags=["Assessments"])
@router.post("/tenants/{tenant_id}/assessments",response_model=AssessmentResponse,status_code=201)
def create_assessment(tenant_id:str,db:Session=Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id==tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404,detail="Tenant not found")
    now = datetime.now(timezone.utc)
    assessment = Assessment(
        id=str(uuid4()),
        tenant_id=tenant.id,
        status="completed",
        started_at=now,
        completed_at=now
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    return assessment
@router.get("/assessments/{assessment_id}",response_model=AssessmentResponse)
def get_assessment(assessment_id:str,db:Session=Depends(get_db)):
    assessment = db.query(Assessment).filter(Assessment.id==assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=404,detail="Assessment not found")
    return assessment
@router.get("/tenants/{tenant_id}/assessments",response_model=list[AssessmentResponse])
def get_assessments(tenant_id:str,db:Session=Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id==tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404,detail="Tenant not found")
    
    return db.query(Assessment).filter(Assessment.tenant_id==tenant.id).all()