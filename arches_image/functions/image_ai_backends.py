import abc


class BaseImageAIBackend(abc.ABC):
    """Abstract base class for image AI analysis backends.

    Subclass this to add support for a new AI provider. Register the subclass
    in IMAGE_AI_BACKENDS in this module.
    """

    def __init__(self, endpoint: str, key: str):
        self.endpoint = endpoint
        self.key = key

    @abc.abstractmethod
    def analyze(self, image_stream) -> dict:
        """Analyze an image and return raw AI attributes.

        Args:
            image_stream: A readable binary stream of the image.

        Returns:
            A dict containing any of:
              - "alt_text": str — a human-readable caption for the image.
              - "tags": list[str] — unfiltered tag strings from the AI service.
        """


class AzureComputerVisionBackend(BaseImageAIBackend):
    """Image AI backend using Azure Cognitive Services Computer Vision."""

    def analyze(self, image_stream) -> dict:
        from azure.cognitiveservices.vision.computervision import ComputerVisionClient
        from azure.cognitiveservices.vision.computervision.models import VisualFeatureTypes
        from msrest.authentication import CognitiveServicesCredentials

        client = ComputerVisionClient(self.endpoint, CognitiveServicesCredentials(self.key))
        response = client.analyze_image_in_stream(
            image_stream,
            visual_features=[VisualFeatureTypes.tags, VisualFeatureTypes.description],
            gender_neutral_caption=True,
            model_version="latest",
            language="en",
        )

        result = {}

        if response.description and response.description.captions:
            result["alt_text"] = response.description.captions[0].text

        if response.tags:
            result["tags"] = [tag.name for tag in response.tags]

        return result


IMAGE_AI_BACKENDS = {
    "azure": AzureComputerVisionBackend,
}

DEFAULT_AI_SERVICE_PROVIDER = next(iter(IMAGE_AI_BACKENDS), "")
