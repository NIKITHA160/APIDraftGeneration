from typing import Annotated, Optional
from pydantic import BaseModel, Field

Sensitivity = Annotated[str, Field(pattern="^(Public|Internal|Confidential)$")]
Source = Annotated[str, Field(pattern="^(internet|repo|document)$")]

class DraftCreateRequest(BaseModel):
    title: Annotated[str, Field(min_length=3, strip_whitespace=True, description="Human title")]
    type_id: Annotated[int, Field(gt=0)]
    category_id: Annotated[int, Field(gt=0)]
    domain_id: Annotated[int, Field(gt=0)]
    subcategory_id: Optional[int] = None
    sensitivity: Optional[Sensitivity] = "Internal"
    source: Optional[Source] = None

import uuid

class DraftCreateResponse(BaseModel):
    id: uuid.UUID


class APIError(BaseModel):
    code: str
    message: str
    trace_id: str
    hint: Optional[str] = None
