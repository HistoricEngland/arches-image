import base64
import importlib
import json

from arches_image.ai_backends.ai_backend_base import BaseImageAIBackend


class AzureFoundryBackend(BaseImageAIBackend):
    """Image AI backend using Azure AI Foundry Cognitive Services."""

    API_VERSION = "2024-12-01-preview"
    DEPLOYMENT = "gpt-4.1"

    def __init__(
        self,
        endpoint: str,
        key: str,
        api_version: str = "",
        deployment: str = "",
        **kwargs,
    ):
        super().__init__(endpoint=endpoint, key=key, **kwargs)
        self.api_version = api_version or self.API_VERSION
        self.deployment = deployment or self.DEPLOYMENT

    def analyze(self, image_stream) -> dict:
        try:
            AzureOpenAI = importlib.import_module("openai").AzureOpenAI
        except ModuleNotFoundError as exc:
            raise RuntimeError(
                "The 'openai' package is required for the ai_backend_azurefoundry backend. "
                "Install it in the active environment to use this provider."
            ) from exc

        image_stream.seek(0)
        image_bytes = image_stream.read()
        encoded_image = base64.b64encode(image_bytes).decode("utf-8")

        client = AzureOpenAI(
            api_key=self.key,
            azure_endpoint=self.endpoint,
            api_version=self.api_version,
        )

        response = client.chat.completions.create(
            model=self.deployment,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You generate image accessibility metadata. "
                        "Return strict JSON with keys alt_text and tags. "
                        "alt_text must be a concise string. "
                        "tags must be an array of short lowercase strings."
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Generate alt text and tags for this image.",
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{encoded_image}",
                            },
                        },
                    ],
                },
            ],
        )

        result = {}

        content = response.choices[0].message.content if response.choices else ""
        payload = json.loads(content) if content else {}

        alt_text = payload.get("alt_text")
        if isinstance(alt_text, str) and alt_text.strip():
            result["alt_text"] = alt_text.strip()

        tags = payload.get("tags", [])
        if isinstance(tags, list):
            result["tags"] = [
                tag for tag in tags if isinstance(tag, str) and tag.strip()
            ]

        return result
