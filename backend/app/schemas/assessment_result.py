from pydantic import BaseModel
from datetime import datetime
from typing import Any,Optional

class AssessmentResultResponse(BaseModel):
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
    created_at:Optional[datetime]=None

    model_config={"from_attributes":True}