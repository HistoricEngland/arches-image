from unittest.mock import Mock, patch

from django.test import RequestFactory
from django.core.files.uploadedfile import SimpleUploadedFile

from arches.app.models import models
from arches_image.ai_backends import infer_ai_service_provider_from_endpoint

from .base_test import BaseImageAITestCase

# These tests can be run from the command line via:
#     python manage.py test tests.arches_image_tests.test_image_ai --settings="tests.test_settings"
# or if using Docker:
#     python manage.py test tests.arches_image_tests.test_image_ai --settings="tests.test_settings_for_docker"


class TestImageAI(BaseImageAITestCase):
    """Tests for the image alt text and tag generation function."""

    EXTENDED_FILE_WIDGET_ID = "f80cc592-a20e-468d-badf-c5e6bf0b7bd5"
    IMAGE_AI_FUNCTION_ID = "2acb6577-64e4-4aea-8a6e-225ec68516f0"

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.request_factory = RequestFactory()

    def test_01_extended_file_datatype_exists(self):
        datatype = models.DDataType.objects.filter(
            datatype="extended-file-list"
        ).first()
        self.assertIsNotNone(datatype)
        self.assertEqual(datatype.classname, "ExtendedFileListDataType")

    def test_02_extended_file_widget_exists(self):
        widget = models.Widget.objects.filter(
            widgetid=self.EXTENDED_FILE_WIDGET_ID
        ).first()
        self.assertIsNotNone(widget)
        self.assertEqual(widget.name, "file-extended")
        self.assertEqual(widget.component, "views/components/widgets/file-extended")

    def test_03_image_ai_function_exists(self):
        function = models.Function.objects.filter(
            functionid=self.IMAGE_AI_FUNCTION_ID
        ).first()
        self.assertIsNotNone(function)
        self.assertEqual(function.classname, "ImageAltTextTagAIGeneration")
        self.assertEqual(
            function.component,
            "views/components/functions/image-alttext-tag-generation",
        )

    def test_04_infers_provider_from_azure_endpoint(self):
        provider = infer_ai_service_provider_from_endpoint(
            "https://demo.services.ai.azure.com"
        )

        self.assertEqual(provider, "ai_backend_azurefoundry")

    def test_05_does_not_infer_provider_from_non_azure_endpoint(self):
        provider = infer_ai_service_provider_from_endpoint("https://api.openai.com/v1")

        self.assertIsNone(provider)

    def test_06_explicit_provider_overrides_inferred_provider(self):
        sample_collection = self.collection_samples[0]["collection_id"]
        self.ai_function.config = {
            **self.base_config,
            "ai_service_provider": "azurefoundry_cogservices",
            "concept_collection": [sample_collection],
        }

        explicit_backend_instance = Mock()
        explicit_backend_instance.analyze.return_value = {
            "alt_text": "explicit",
            "tags": [],
        }
        explicit_backend_class = Mock(return_value=explicit_backend_instance)
        inferred_backend_class = Mock()

        request = self.request_factory.get("/fake", data={"query": "", "page": "1"})

        with patch(
            "arches_image.functions.image_alttext_tag_generation.IMAGE_AI_BACKENDS",
            {
                "ai_backend_azurefoundry": inferred_backend_class,
                "azurefoundry_cogservices": explicit_backend_class,
            },
        ):
            with open(self.test_image_path, "rb") as image_stream:
                self.ai_function.return_image_ai_attributes(
                    request=request,
                    image_stream=image_stream,
                    ai_endpoint="https://demo.services.ai.azure.com",
                    ai_key="not-a-real-key",
                )

        explicit_backend_class.assert_called_once_with(
            endpoint="https://demo.services.ai.azure.com",
            key="not-a-real-key",
        )
        inferred_backend_class.assert_not_called()

    def test_07_return_image_ai_attributes_infers_provider_from_endpoint(self):
        sample_tag = self.collection_samples[0]["sample_label"]
        sample_collection = self.collection_samples[0]["collection_id"]

        self.ai_function.config = {
            **self.base_config,
            "ai_service_provider": "",
            "concept_collection": [sample_collection],
        }

        mock_backend_instance = Mock()
        mock_backend_instance.analyze.return_value = {
            "alt_text": "An old stone archway",
            "tags": [sample_tag, "NotInConcept"],
        }
        mock_backend_class = Mock(return_value=mock_backend_instance)

        request = self.request_factory.get("/fake", data={"query": "", "page": "1"})

        with patch(
            "arches_image.functions.image_alttext_tag_generation.IMAGE_AI_BACKENDS",
            {
                "ai_backend_azurefoundry": mock_backend_class,
                "azurefoundry_cogservices": mock_backend_class,
            },
        ):
            with open(self.test_image_path, "rb") as image_stream:
                result = self.ai_function.return_image_ai_attributes(
                    request=request,
                    image_stream=image_stream,
                    ai_endpoint="https://demo.services.ai.azure.com",
                    ai_key="not-a-real-key",
                )

        mock_backend_class.assert_called_once_with(
            endpoint="https://demo.services.ai.azure.com",
            key="not-a-real-key",
        )
        mock_backend_instance.analyze.assert_called_once()
        analyze_arg = mock_backend_instance.analyze.call_args.args[0]
        self.assertTrue(hasattr(analyze_arg, "read"))
        self.assertEqual(
            result,
            {
                "alt_text": "An old stone archway",
                "tags": sample_tag,
            },
        )

    def test_08_check_tags_against_concepts_uses_multiple_collections(self):
        first_collection = self.collection_samples[0]
        second_collection = self.collection_samples[1]

        self.ai_function.config = {
            **self.base_config,
            "concept_collection": [
                first_collection["collection_id"],
                second_collection["collection_id"],
            ],
        }

        request = self.request_factory.get("/fake", data={"query": "", "page": "1"})

        filtered_tags = self.ai_function.check_tags_against_concepts(
            request=request,
            tags=[
                first_collection["sample_label"].lower(),
                second_collection["sample_label"].lower(),
                "unknown",
            ],
        )

        self.assertIn(first_collection["sample_label"], filtered_tags)
        self.assertIn(second_collection["sample_label"], filtered_tags)

    def test_09_check_tags_against_concepts_supports_legacy_single_collection_value(
        self,
    ):
        first_collection = self.collection_samples[0]

        self.ai_function.config = {
            **self.base_config,
            "concept_collection": first_collection["collection_id"],
        }

        request = self.request_factory.get("/fake", data={"query": "", "page": "1"})

        filtered_tags = self.ai_function.check_tags_against_concepts(
            request=request,
            tags=[first_collection["sample_label"].lower(), "street"],
        )

        self.assertIn(first_collection["sample_label"], filtered_tags)

    def test_10_non_image_file_is_ignored(self):
        self.ai_function.config = {
            **self.base_config,
            "image_node": "image_node_id",
        }

        tile = Mock()
        tile.data = {
            "image_node_id": [
                {
                    "name": "notes.txt",
                }
            ]
        }

        request = self.request_factory.post(
            "/fake",
            data={
                "file": SimpleUploadedFile(
                    "notes.txt",
                    b"not-image-content",
                    content_type="text/plain",
                )
            },
        )

        with patch.object(
            self.ai_function, "return_image_ai_attributes"
        ) as mock_return_ai:
            self.ai_function.save_image_ai_attributes(tile=tile, request=request)

        mock_return_ai.assert_not_called()
        tile.save.assert_called_once()
