from uuid import uuid4
from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models.tenant import Tenant 
from app.schemas.tenant import TenantCreate,TenantResponse

router = APIRouter(

    prefix="/tenants",
    tags=["tenants"]
)

@router.post("/",response_model=TenantResponse,status_code=201)
def create_tenant(tenant_daa:TenantCreate, db:Session = Depends(get_db)):
    tenant = Tenant(id=str(uuid4()), name=tenant_daa.name, microsoft_tenant_id=tenant_daa.microsoft_tenant_id)
    db.add(tenant)

    try:
        db.commit()
        db.refresh(tenant)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,detail="Microsoft tenant is already registered")
    return tenant
@router.get("/",response_model=list[TenantResponse])
def get_tenants(db:Session = Depends(get_db)):
    return db.query(Tenant).all()