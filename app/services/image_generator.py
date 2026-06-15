from urllib.parse import quote_plus
from app.logger import get_logger

logger = get_logger(__name__)


class ImageGenerator:
    """Mock marketing image URL generator.

    Uses picsum.photos as a free, no-auth image service and seeds it with
    the prompt so the same prompt yields the same image.
    """

    BASE_URL = "https://picsum.photos/seed/{seed}/800/600"

    def generate(self, prompt: str) -> str:
        if not prompt or not prompt.strip():
            raise ValueError("Prompt must not be empty")
        seed = quote_plus(prompt.strip().lower().replace(" ", "-"))
        url = self.BASE_URL.format(seed=seed)
        logger.info("Generated image URL for prompt: %r -> %s", prompt, url)
        return url
