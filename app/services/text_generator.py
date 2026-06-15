import random
from app.logger import get_logger

logger = get_logger(__name__)


class TextGenerator:
    """Mock marketing text generator.

    Picks a randomized template-based caption so each call produces a distinct
    piece of copy from the same prompt — sufficient to stand in for an LLM.
    """

    TEMPLATES = [
        "🚀 {prompt}! Don't miss out — limited spots available. Sign up today!",
        "✨ Exciting news: {prompt}. Join thousands who are already on board!",
        "🎯 {prompt} — your next big opportunity is just one click away.",
        "🔥 Hot off the press: {prompt}! Grab the offer before it's gone.",
        "💡 Transform your journey today. {prompt}. Learn more now!",
    ]

    def generate(self, prompt: str) -> str:
        if not prompt or not prompt.strip():
            raise ValueError("Prompt must not be empty")
        text = random.choice(self.TEMPLATES).format(prompt=prompt.strip())
        logger.info("Generated marketing text for prompt: %r", prompt)
        return text
