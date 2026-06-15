from contextlib import asynccontextmanager
from typing import List

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from app.database import Campaign, get_db, init_db
from app.logger import get_logger
from app.models import (
    CampaignCreate,
    CampaignOut,
    GenerateImageResponse,
    GenerateRequest,
    GenerateTextResponse,
)
from app.services.image_generator import ImageGenerator
from app.services.scheduler import scheduler
from app.services.text_generator import TextGenerator

logger = get_logger(__name__)
text_generator = TextGenerator()
image_generator = ImageGenerator()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    scheduler.start()
    scheduler.reschedule_pending()
    logger.info("Application startup complete")
    yield
    scheduler.shutdown()
    logger.info("Application shutdown complete")


app = FastAPI(
    title="AI Marketing Automation System",
    description="Generate marketing text/images and schedule SMS campaigns.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["meta"])
def root():
    return {
        "service": "AI Marketing Automation System",
        "docs": "/docs",
    }


@app.post(
    "/generate/text",
    response_model=GenerateTextResponse,
    tags=["generation"],
)
def generate_text(req: GenerateRequest):
    try:
        text = text_generator.generate(req.prompt)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return GenerateTextResponse(prompt=req.prompt, text=text)


@app.post(
    "/generate/image",
    response_model=GenerateImageResponse,
    tags=["generation"],
)
def generate_image(req: GenerateRequest):
    try:
        url = image_generator.generate(req.prompt)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return GenerateImageResponse(prompt=req.prompt, image_url=url)


@app.post(
    "/campaigns",
    response_model=CampaignOut,
    status_code=status.HTTP_201_CREATED,
    tags=["campaigns"],
)
def create_campaign(payload: CampaignCreate, db: Session = Depends(get_db)):
    campaign = Campaign(
        campaign_name=payload.campaign_name,
        prompt=payload.prompt,
        phone=payload.phone,
        schedule_time=payload.schedule_time,
        status="pending",
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    scheduler.schedule_campaign(campaign.id, campaign.schedule_time)
    logger.info("Created campaign %s (%s)", campaign.id, campaign.campaign_name)
    return campaign


@app.get(
    "/campaigns",
    response_model=List[CampaignOut],
    tags=["campaigns"],
)
def list_campaigns(db: Session = Depends(get_db)):
    return db.query(Campaign).order_by(Campaign.schedule_time).all()


@app.get(
    "/campaigns/{campaign_id}",
    response_model=CampaignOut,
    tags=["campaigns"],
)
def get_campaign(campaign_id: int, db: Session = Depends(get_db)):
    campaign = db.get(Campaign, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@app.delete(
    "/campaigns/{campaign_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["campaigns"],
)
def delete_campaign(campaign_id: int, db: Session = Depends(get_db)):
    campaign = db.get(Campaign, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    scheduler.cancel_campaign(campaign_id)
    db.delete(campaign)
    db.commit()
    return None


@app.post(
    "/campaigns/{campaign_id}/send-now",
    response_model=CampaignOut,
    tags=["campaigns"],
)
def send_now(campaign_id: int, db: Session = Depends(get_db)):
    """Trigger an immediate send (useful for testing without waiting)."""
    campaign = db.get(Campaign, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    from datetime import datetime
    scheduler.schedule_campaign(campaign_id, datetime.now())
    return campaign
