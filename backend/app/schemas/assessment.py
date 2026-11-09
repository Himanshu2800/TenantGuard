from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class AssessmentResponse(BaseModel):
    id:str
    tenant_id:str
    status:str
    started_at:Optional[datetime] = None
    completed_at:Optional[datetime] = None
    model_config = {"from attributes": True} 