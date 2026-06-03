from urllib.parse import urlparse

from arches_image.ai_backends.ai_backend_azurefoundry import AzureFoundryBackend


IMAGE_AI_BACKENDS = {
    "ai_backend_azurefoundry": AzureFoundryBackend,
    "azurefoundry_cogservices": AzureFoundryBackend,
}


def infer_ai_service_provider_from_endpoint(endpoint: str):
    if not endpoint:
        return None

    parsed = urlparse(endpoint)
    hostname = (parsed.hostname or "").lower()
    path = (parsed.path or "").lower()

    # Azure AI Foundry / Azure OpenAI style endpoints
    if (
        ".services.ai.azure.com" in hostname
        or ".openai.azure.com" in hostname
        or ("azure.com" in hostname and "/openai" in path)
    ):
        return "ai_backend_azurefoundry"

    return None


DEFAULT_AI_SERVICE_PROVIDER = next(iter(IMAGE_AI_BACKENDS), "")
