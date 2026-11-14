from uuid import uuid4
from datetime import datetime, timezone
import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.assessment import Assessment
from app.models.tenant import Tenant
from app.schemas.assessment import AssessmentResponse
from app.core.config import settings
from app.services.graph_client import GraphClient
from app.services.user_inventory import normalize_users
from app.services.check_runner import run_assessment
router = APIRouter(tags=["Assessments"])
logger = logging.getLogger(__name__)
@router.post(
    "/tenants/{tenant_id}/assessments",
    response_model=AssessmentResponse,
    status_code=201
)
def create_assessment(
    tenant_id: str,
    db: Session = Depends(get_db)
):
    tenant = db.query(Tenant).filter(
        Tenant.id == tenant_id
    ).first()
    if not tenant:
        raise HTTPException(
            status_code=404,
            detail="Tenant not found"
        )
    if tenant.microsoft_tenant_id != settings.tenant_id:
        raise HTTPException(
            status_code=409,
            detail="Tenant is not connected to the configured Microsoft directory"
        )
    assessment = Assessment(
        id=str(uuid4()),
        tenant_id=tenant.id,
        status="running",
        started_at=datetime.now(timezone.utc),
        users_assessed=0,
        findings_created=0
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    try:
        graph_client = GraphClient()
        graph_users = graph_client.get_users()
        inventory = normalize_users(graph_users)
        mfa_report = graph_client.get_mfa_registration_details()
        security_defaults_policy = graph_client.get_security_defaults_policy()
        authorization_policy = graph_client.get_authorization_policy()
        configuration = {
            "m365": {
                **inventory,
                "mfa_registration_report": mfa_report,
                "security_defaults_policy": security_defaults_policy,
                "authorization_policy": authorization_policy
            }
        }
        result = run_assessment(
            db=db,
            configuration=configuration,
            tenant_id=tenant.id,
            assessment_id=assessment.id
        )
        assessment.users_assessed = inventory["total_users"]
        assessment.findings_created = result["findings_created"]
        assessment.status = "completed"
        assessment.completed_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(assessment)
        return assessment
    except Exception:
        db.rollback()

        logger.exception(
            "Assessment %s failed",
            assessment.id
        )
        failed_assessment = db.query(Assessment).filter(
            Assessment.id == assessment.id
        ).first()
        if failed_assessment:
            failed_assessment.status = "failed"
            failed_assessment.completed_at = datetime.now(timezone.utc)
            db.commit()
        raise HTTPException(
            status_code=502,
            detail="Assessment failed during Microsoft Graph retrieval or check execution."
        )
@router.get(
    "/assessments/{assessment_id}",
    response_model=AssessmentResponse
)
def get_assessment(
    assessment_id: str,
    db: Session = Depends(get_db)
):
    assessment = db.query(Assessment).filter(
        Assessment.id == assessment_id
    ).first()
    if not assessment:
        raise HTTPException(
            status_code=404,
            detail="Assessment not found"
        )
    return assessment
@router.get(
    "/tenants/{tenant_id}/assessments",
    response_model=list[AssessmentResponse]
)
def get_assessments(
    tenant_id: str,
    db: Session = Depends(get_db)
):
    tenant = db.query(Tenant).filter(
        Tenant.id == tenant_id
    ).first()
    if not tenant:
        raise HTTPException(
            status_code=404,
            detail="Tenant not found"
        )
    return db.query(Assessment).filter(
        Assessment.tenant_id == tenant.id
    ).all()
