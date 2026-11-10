from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.tenant import Tenant
from app.services.risk_engine import calculate_tenant_risk

router = APIRouter(tags=["Risk"])
@router.get("/tenants/{tenant_id}/risk")
def get_tenant_risk(tenant_id:str,db:Session = Depends(get_db)):
    tenant=db.query(Tenant).filter(Tenant.id==tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404,detail="Tenant not found")
    risk_score = calculate_tenant_risk(db,tenant_id)
    return{"tenant_id":tenant_id,"risk_score":risk_score,"risk_level":("Critical" if risk_score >=75 else "High" if risk_score>=50 else "Medium" if risk_score>=25 else "Low")}