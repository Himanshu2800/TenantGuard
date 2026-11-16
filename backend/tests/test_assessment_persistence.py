import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.services.result_generator import generate_assessment_results
from app.database import Base
from app.models import Tenant, Assessment, AssessmentResult, Finding
from app.services.check_runner import run_assessment
@pytest.fixture
def db_session():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    TestingSessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)
    Base.metadata.create_all(bind=engine)
    db=TestingSessionLocal()
    tenant=Tenant(id="test-tenant",name="Test Tenant")
    assessment=Assessment(id="test-assessment",tenant_id="test-tenant",status="pending")
    db.add_all([tenant,assessment])
    db.commit()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()

def test_assessment_saves_results_and_only_creates_confirmed_findings(db_session):
    configuration={"users":[{"user":"test@example.com","legacy_auth_enabled":True}],"mfa_registration_report":{"available":False,"registrations":[],"reason":"Test licensing limitation."}}
    response=run_assessment(db_session,configuration,"test-tenant","test-assessment")
    saved_results=db_session.query(AssessmentResult).filter(AssessmentResult.assessment_id=="test-assessment").all()
    saved_findings=db_session.query(Finding).filter(Finding.assessment_id=="test-assessment").all()
    assert response["results_saved"]==4
    assert response["findings_created"]==1
    assert len(saved_results)==4
    assert len(saved_findings)==1
    statuses={result.check_id:result.status for result in saved_results}
    assert statuses["M365-001"]=="NOT_ASSESSED"
    assert statuses["M365-002"]=="FAIL"
    assert statuses["M365-003"]=="NOT_ASSESSED"
    assert statuses["M365-004"]=="NOT_ASSESSED"
    assert saved_findings[0].check_id=="M365-002"
    assert saved_findings[0].resource=="test@example.com"
def test_assessment_result_deduplication(db_session):
    results=[
        {"check_id":"M365-003","title":"Security Defaults enabled","severity":"high","status":"PASS","resource":"Tenant-wide","evidence":{"is_enabled":True},"recommendation":"No action required."},
        {"check_id":"M365-003","title":"Security Defaults enabled","severity":"high","status":"PASS","resource":"Tenant-wide","evidence":{"is_enabled":True},"recommendation":"No action required."},
        {"check_id":"M365-001","title":"MFA check","severity":"high","status":"NOT_ASSESSED","resource":"Tenant-wide","evidence":{},"recommendation":"Verify MFA."}
    ]
    first_run=generate_assessment_results(db_session,results,"test-tenant","test-assessment")
    db_session.commit()
    second_run=generate_assessment_results(db_session,results,"test-tenant","test-assessment")
    assert len(first_run)==2
    assert len(second_run)==0
    assert db_session.query(AssessmentResult).count()==2
