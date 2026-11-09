from pydantic import BaseModel, Field
from typing import Optional
class TenantCreate(BaseModel):
    name: str = Field(min_length=2,max_length=150)
    microsoft_tenant_id:Optional[str] = None

class TenantResponse(BaseModel):
    id:str
    name:str
    microsoft_tenant_id:Optional[str]
    model_config = {"from_attributes": True}
    