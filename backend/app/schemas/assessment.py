from pydantic import BaseModel
from datetime import datetime
from typing import Optional
class AssessmentResponse(BaseModel):
    id:str
    tenant_id:str
    status:str
    users_assessed:int=0
    findings_created:int=0
    started_at:Optional[datetime] = None
    completed_at:Optional[datetime] = None
    model_config = {"from_attributes": True} 