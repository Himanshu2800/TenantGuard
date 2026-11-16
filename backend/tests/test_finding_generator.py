import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base
from app.models import Tenant, Assessment, Finding
from app.services.finding_generator import generate_findings

@pytest.fixture
def db_session():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    TestingSessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)
    Base.metadata.create_all(bind=engine)
    db=TestingSessionLocal()
    db.add(Tenant(id="test-tenant",name="Test Tenant"))
    db.add(Assessment(id="test-assessment",tenant_id="test-tenant",status="pending"))
    db.commit()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
def test_resource_aware_deduplication(db_session):
    results=[
        {"check_id":"M365-001","title":"MFA is not enabled","severity":"high","status":"FAIL","resource":"user1@example.com","evidence":{"mfa_enabled":False},"recommendation":"Enable MFA."},
        {"check_id":"M365-001","title":"MFA is not enabled","severity":"high","status":"FAIL","resource":"user1@example.com","evidence":{"mfa_enabled":False},"recommendation":"Enable MFA."},
        {"check_id":"M365-001","title":"MFA is not enabled","severity":"high","status":"FAIL","resource":"user2@example.com","evidence":{"mfa_enabled":False},"recommendation":"Enable MFA."}
    ]
    first_run=generate_findings(db_session,results,"test-tenant","test-assessment")
    db_session.commit()
    second_run=generate_findings(db_session,results,"test-tenant","test-assessment")
    assert len(first_run)==2
    assert len(second_run)==0
    assert db_session.query(Finding).count()==2
