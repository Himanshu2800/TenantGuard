from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.assessment import Assessment
from app.models.tenant import Tenant
from app.models.finding import Finding
from app.schemas.finding import FindingCreate, FindingResponse

router = APIRouter(tags=["Findings"])
@router.post("/tenants/{tenant_id}/assessments/{assessment_id}/findings", response_model=FindingResponse,status_code=201)
def create_finding(tenant_id:str,assessment_id:str,finding_data:FindingCreate, db:Session=Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    assessment = db.query(Assessment).filter(Assessment.id == assessment_id, Assessment.tenant_id == tenant_id).first()
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found for this tenant")
    finding = Finding(id=str(uuid4()),tenant_id=tenant_id,assessment_id=assessment_id,check_id=finding_data.check_id,title=finding_data.title,severity=finding_data.severity,resource=finding_data.resource,evidence=finding_data.evidence,recommendation=finding_data.recommendation)
    db.add(finding)
    db.commit()
    db.refresh(finding)
    return finding

@router.get("/findings/{finding_id}", response_model=FindingResponse)
def get_finding(finding_id:str, db:Session=Depends(get_db)):
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    return finding
@router.get("/tenants/{tenant_id}/findings", response_model=list[FindingResponse])
def get_tenant_findings(tenant_id:str,db:Session=Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404,detail="Tenant not found")
    findings = db.query(Finding).filter(Finding.tenant_id==tenant_id).all()
    return findings
@router.get("/assessments/{assessment_id}/findings",response_model=list[FindingResponse])
def get_assessment_findings(assessment_id:str,db:Session=Depends(get_db)):
    assessment = db.query(Assessment).filter(Assessment.id==assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=404,detail="Assessment not found")
    findings=db.query(Finding).filter(Finding.assessment_id==assessment_id).all()
    return findings
