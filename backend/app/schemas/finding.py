from pydantic import BaseModel
from typing import Any

class FindingCreate(BaseModel):
    check_id:str
    title:str
    severity:str
    resource:str
    evidence:dict[str,Any]
    recommendation:str

class FindingResponse(BaseModel):
    id:str
    tenant_id:str
    assessment_id:str
    check_id:str
    title:str
    severity:str
    status:str
    resource:str
    evidence:dict[str,Any]
    recommendation:str
    model_config={"from_attributes": True}

