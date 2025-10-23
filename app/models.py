from typing import Literal, Optional, List
from pydantic import BaseModel

FeatureType = Literal["translate_zh_en", "translate_en_zh", "summarize"]

class RunRequest(BaseModel):
    feature: FeatureType
    input_text: str
    stream: bool = False

class RunResponse(BaseModel):
    feature: FeatureType
    input_text: str
    result: str

class TaskSubmitRequest(BaseModel):
    feature: FeatureType
    input_text: str

class TaskSubmitResponse(BaseModel):
    job_id: str
    status: str

class TaskStatusResponse(BaseModel):
    job_id: str
    status: str
    feature: FeatureType
    input_text: str
    result: Optional[str] = None
    error: Optional[str] = None
    chunks: Optional[List[str]] = None