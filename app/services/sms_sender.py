from app.logger import get_logger

logger = get_logger(__name__)


class SMSSender:
    """Simulates SMS delivery by printing the message to the console."""

    def send(
        self,
        phone: str,
        campaign_name: str,
        text: str,
        image_url: str,
    ) -> None:
        if not phone:
            raise ValueError("Phone number must not be empty")

        message = (
            f"\nSending marketing message to {phone}\n\n"
            f"Campaign: {campaign_name}\n\n"
            f"Generated Text:\n{text}\n\n"
            f"Generated Image:\n{image_url}\n"
        )
        print(message)
        logger.info(
            "SMS dispatched to %s for campaign %r", phone, campaign_name
        )
