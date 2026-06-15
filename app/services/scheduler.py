from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.date import DateTrigger

from app.database import Campaign, SessionLocal
from app.logger import get_logger
from app.services.image_generator import ImageGenerator
from app.services.sms_sender import SMSSender
from app.services.text_generator import TextGenerator

logger = get_logger(__name__)


class CampaignScheduler:
    """Wraps APScheduler to schedule and run marketing campaigns."""

    def __init__(self) -> None:
        self._scheduler = BackgroundScheduler()
        self._text_generator = TextGenerator()
        self._image_generator = ImageGenerator()
        self._sms_sender = SMSSender()

    def start(self) -> None:
        if not self._scheduler.running:
            self._scheduler.start()
            logger.info("Campaign scheduler started")

    def shutdown(self) -> None:
        if self._scheduler.running:
            self._scheduler.shutdown(wait=False)
            logger.info("Campaign scheduler stopped")

    def schedule_campaign(self, campaign_id: int, run_at: datetime) -> None:
        """Schedule a job to send the campaign at `run_at`.

        If `run_at` is in the past, the job runs immediately.
        """
        job_id = f"campaign-{campaign_id}"
        try:
            self._scheduler.remove_job(job_id)
        except Exception:
            pass

        trigger_time = run_at if run_at > datetime.now() else datetime.now()
        self._scheduler.add_job(
            self._run_campaign,
            trigger=DateTrigger(run_date=trigger_time),
            args=[campaign_id],
            id=job_id,
            replace_existing=True,
        )
        logger.info(
            "Campaign %s scheduled for %s", campaign_id, trigger_time
        )

    def cancel_campaign(self, campaign_id: int) -> None:
        job_id = f"campaign-{campaign_id}"
        try:
            self._scheduler.remove_job(job_id)
            logger.info("Cancelled scheduled job for campaign %s", campaign_id)
        except Exception:
            logger.warning("No active job to cancel for campaign %s", campaign_id)

    def _run_campaign(self, campaign_id: int) -> None:
        session = SessionLocal()
        try:
            campaign = session.get(Campaign, campaign_id)
            if not campaign:
                logger.error("Campaign %s not found at run time", campaign_id)
                return
            if campaign.status == "sent":
                logger.info("Campaign %s already sent; skipping", campaign_id)
                return

            text = self._text_generator.generate(campaign.prompt)
            image_url = self._image_generator.generate(campaign.prompt)
            self._sms_sender.send(
                campaign.phone, campaign.campaign_name, text, image_url
            )

            campaign.generated_text = text
            campaign.generated_image_url = image_url
            campaign.status = "sent"
            campaign.sent_at = datetime.utcnow()
            session.commit()
        except Exception as exc:
            session.rollback()
            logger.exception("Failed to send campaign %s: %s", campaign_id, exc)
            campaign = session.get(Campaign, campaign_id)
            if campaign:
                campaign.status = "failed"
                session.commit()
        finally:
            session.close()

    def reschedule_pending(self) -> None:
        """On startup, reschedule any pending campaigns from the DB."""
        session = SessionLocal()
        try:
            pending = (
                session.query(Campaign)
                .filter(Campaign.status == "pending")
                .all()
            )
            for c in pending:
                self.schedule_campaign(c.id, c.schedule_time)
            logger.info("Rescheduled %d pending campaign(s)", len(pending))
        finally:
            session.close()


scheduler = CampaignScheduler()
