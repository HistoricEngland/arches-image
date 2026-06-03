import os

from django.core.management import call_command
from django.test import TestCase

from arches.app.models import models
from arches.app.models.concept import Concept

from arches_image.functions.image_alttext_tag_generation import (
    ImageAltTextTagAIGeneration,
)


class BaseImageAITestCase(TestCase):
    """Base test case for image AI function tests.

    Uses class-level setup/teardown to mirror the shared pattern used by
    Historic England test suites.
    """

    @classmethod
    def setUpTestData(cls):
        fixture_package_path = os.path.join("tests", "fixtures", "pkg")

        # Load fixture package so tests can exercise real concept collections.
        call_command(
            "packages",
            "-o",
            "load_package",
            "-s",
            fixture_package_path,
            "-ow",
            "overwrite",
            "-y",
        )

        collection_samples = []
        for collection in models.Concept.objects.filter(nodetype="Collection"):
            collection_id = str(collection.conceptid)
            values = Concept().get_child_collections_hierarchically(
                collection_id,
                offset=0,
                limit=100,
                query="",
            )
            labels = [
                item[0]["value"]
                for item in values
                if item and item[0] and item[0].get("value")
            ]
            if labels:
                collection_samples.append(
                    {
                        "collection_id": collection_id,
                        "sample_label": labels[0],
                    }
                )
            if len(collection_samples) >= 2:
                break

        if not collection_samples:
            raise RuntimeError("No fixture concept collections with values were found.")

        cls.ai_function = ImageAltTextTagAIGeneration()
        cls.base_config = {
            "ai_service_provider": "",
            "ai_service_endpoint": "https://example.services.ai.azure.com",
            "ai_service_key": "test-key",
            "concept_collection": [],
        }
        cls.collection_samples = collection_samples
        cls.test_image_path = os.path.join("tests", "test_data", "Stonehenge1.jpg")

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
