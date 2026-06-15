from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class CampaignCreate(BaseModel):
    campaign_name: str = Field(..., min_length=1)
    prompt: str = Field(..., min_length=1)
    phone: str = Field(..., min_length=3)
    schedule_time: datetime


class CampaignOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    campaign_name: str
    prompt: str
    phone: str
    schedule_time: datetime
    status: str
    generated_text: Optional[str] = None
    generated_image_url: Optional[str] = None
    created_at: datetime
    sent_at: Optional[datetime] = None


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1)


class GenerateTextResponse(BaseModel):
    prompt: str
    text: str


class GenerateImageResponse(BaseModel):
    prompt: str
    image_url: str
