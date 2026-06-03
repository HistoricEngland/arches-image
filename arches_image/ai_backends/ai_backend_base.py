import abc


class BaseImageAIBackend(abc.ABC):
    """Abstract base class for image AI analysis backends.

    Subclass this to add support for a new AI provider.
    """

    def __init__(self, endpoint: str, key: str, **kwargs):
        self.endpoint = endpoint
        self.key = key

    @abc.abstractmethod
    def analyze(self, image_stream) -> dict:
        """Analyze an image and return raw AI attributes.

        Args:
            image_stream: A readable binary stream of the image.

        Returns:
            A dict containing any of:
              - "alt_text": str - a human-readable caption for the image.
              - "tags": list[str] - unfiltered tag strings from the AI service.
        """
